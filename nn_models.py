"""Neural models, all with three horizon heads: M = ConvLSTM, B3 = per-cell LSTM, and the pre-registered
follow-ups (docs/PREREGISTRATION.md): G = ConvGRU, U = small U-Net, R = persistence-residual ConvLSTM; and the Wave D
draft (docs/PREREGISTRATION_WAVE_D_DRAFT.md, not yet registered or run): P = persistence-residual PredRNN-v2,
S = persistence-residual SimVP.

Both read the same input sequence (12 steps x 6 channels) and are trained with a masked,
positive-weighted binary cross-entropy over KNOWN cells only. Training samples are origins; a
head contributes to the loss only where its (origin, horizon) label window is allowed by the
rolling-origin cut-off (otherwise its mask is zero).
"""
from __future__ import annotations
import os
from datetime import date
from typing import Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import config as C
import rolling as R
from dataset import Samples
from sklearn.metrics import average_precision_score

NH = len(C.HORIZONS)
IN_CH = 6
VARIANTS = {"env": 6, "sight": 9, "sight_month": 11, "sight_month_pers": 12}   # input channels per variant
PERS_CLIP = 0.02                       # R: persistence is clipped to [0.02, 0.98] before the logit


def build_input(S: Samples, k: int, variant: str = "env") -> np.ndarray:
    """(12, C, H, W) input for sample k. env: the 6 anomaly/mask channels; sight: + 3 recent-sightings
    channels (any stage, hopper/band, surveyed in the step); sight_month: + sin/cos of the step's
    calendar month (constant maps); sight_month_pers: + the persistence-rule map of the target, computed from the
    same sightings window and repeated over the 12 steps (used by R). Sightings of a step end exactly at the step's
    end (<= origin)."""
    x = S.window(k)
    if variant == "env":
        return x
    parts = [x, S.sight_window(k).astype(np.float32)]
    if variant in ("sight_month", "sight_month_pers"):
        ends = S.step_end[S.win_start[k]:S.win_stop[k]]
        m = np.array([int(str(e)[5:7]) for e in ends])
        a = 2 * np.pi * (m - 1) / 12
        sc = np.stack([np.sin(a), np.cos(a)], 1).astype(np.float32)          # (12, 2)
        parts.append(np.broadcast_to(sc[:, :, None, None], (len(m), 2, C.N_ROWS, C.N_COLS)))
    if variant == "sight_month_pers":
        from baselines import Persistence      # lazy: baselines pulls in lightgbm
        p = Persistence(0 if S.target == "any" else 1).predict(S, [k])[0].astype(np.float32)
        parts.append(np.broadcast_to(p[None, None], (C.SEQ_LEN, 1, C.N_ROWS, C.N_COLS)))
    return np.concatenate(parts, 1)


# ------------------------------------------------------------------ ConvLSTM
class ConvLSTMCell(nn.Module):
    def __init__(self, c_in: int, c_hid: int, k: int = 3):
        super().__init__()
        self.c_hid = c_hid
        self.conv = nn.Conv2d(c_in + c_hid, 4 * c_hid, k, padding=k // 2)

    def forward(self, x, state):
        h, c = state
        i, f, g, o = torch.chunk(self.conv(torch.cat([x, h], 1)), 4, 1)
        c = torch.sigmoid(f) * c + torch.sigmoid(i) * torch.tanh(g)
        h = torch.sigmoid(o) * torch.tanh(c)
        return h, c


class ConvLSTMNet(nn.Module):
    """ConvLSTM layers (default 2: 32, 64 channels, 3x3) and three 1x1 heads -> logits (B, 3, H, W)."""

    def __init__(self, c_in: int = IN_CH, hidden=(32, 64), dropout: float = 0.0):
        super().__init__()
        self.cells = nn.ModuleList([ConvLSTMCell(a, b) for a, b in zip((c_in,) + tuple(hidden[:-1]), hidden)])
        self.hidden = tuple(hidden)
        self.drop = nn.Dropout2d(dropout)
        self.head = nn.Conv2d(hidden[-1], NH, 1)

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, _, H, W = x.shape
        st = [(x.new_zeros(B, h, H, W), x.new_zeros(B, h, H, W)) for h in self.hidden]
        for t in range(T):
            inp = x[:, t]
            for li, cell in enumerate(self.cells):
                st[li] = cell(inp, st[li])
                inp = st[li][0]
        return self.head(self.drop(inp))

# ------------------------------------------------------------------ G: ConvGRU
class ConvGRUCell(nn.Module):
    def __init__(self, c_in: int, c_hid: int, k: int = 3):
        super().__init__()
        self.c_hid = c_hid
        self.gates = nn.Conv2d(c_in + c_hid, 2 * c_hid, k, padding=k // 2)
        self.cand = nn.Conv2d(c_in + c_hid, c_hid, k, padding=k // 2)

    def forward(self, x, h):
        z, r = torch.chunk(torch.sigmoid(self.gates(torch.cat([x, h], 1))), 2, 1)
        n = torch.tanh(self.cand(torch.cat([x, r * h], 1)))
        return (1 - z) * h + z * n


class ConvGRUNet(nn.Module):
    """ConvGRU layers (default 2: 32, 64 channels, 3x3) and three 1x1 heads -> logits (B, 3, H, W)."""

    def __init__(self, c_in: int = IN_CH, hidden=(32, 64), dropout: float = 0.0):
        super().__init__()
        self.cells = nn.ModuleList([ConvGRUCell(a, b) for a, b in zip((c_in,) + tuple(hidden[:-1]), hidden)])
        self.hidden = tuple(hidden)
        self.drop = nn.Dropout2d(dropout)
        self.head = nn.Conv2d(hidden[-1], NH, 1)

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, _, H, W = x.shape
        st = [x.new_zeros(B, h, H, W) for h in self.hidden]
        for t in range(T):
            inp = x[:, t]
            for li, cell in enumerate(self.cells):
                st[li] = cell(inp, st[li])
                inp = st[li]
        return self.head(self.drop(inp))


# ------------------------------------------------------------------ U: small U-Net
def _block(ci: int, co: int) -> nn.Sequential:
    return nn.Sequential(nn.Conv2d(ci, co, 3, padding=1), nn.BatchNorm2d(co), nn.ReLU(inplace=True),
                         nn.Conv2d(co, co, 3, padding=1), nn.BatchNorm2d(co), nn.ReLU(inplace=True))


class UNetSmall(nn.Module):
    """The 12 steps stacked as channels; encoder 32/64/128 with two 2x2 poolings (28x24 -> 14x12 -> 7x6),
    bilinear upsampling with skips, three 1x1 heads. No recurrence: time enters through the first convolution."""

    def __init__(self, c_in: int = IN_CH, steps: int = C.SEQ_LEN, width=(32, 64, 128), dropout: float = 0.0):
        super().__init__()
        w0, w1, w2 = width
        self.e1, self.e2, self.e3 = _block(c_in * steps, w0), _block(w0, w1), _block(w1, w2)
        self.d2, self.d1 = _block(w2 + w1, w1), _block(w1 + w0, w0)
        self.drop = nn.Dropout2d(dropout)
        self.head = nn.Conv2d(w0, NH, 1)

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, Cc, H, W = x.shape
        e1 = self.e1(x.reshape(B, T * Cc, H, W))
        e2 = self.e2(F.max_pool2d(e1, 2))
        e3 = self.e3(F.max_pool2d(e2, 2))
        up = lambda a, ref: F.interpolate(a, size=ref.shape[-2:], mode="bilinear", align_corners=False)
        d2 = self.d2(torch.cat([up(e3, e2), e2], 1))
        d1 = self.d1(torch.cat([up(d2, e1), e1], 1))
        return self.head(self.drop(d1))


# ------------------------------------------- R: persistence-residual ConvLSTM
class ResidualConvLSTMNet(nn.Module):
    """logit_h = a_h * logit(clip(P)) + b_h + ConvLSTM correction_h, with P the persistence map (last input
    channel). The correction head starts at zero, so an untrained R is exactly calibrated persistence."""

    def __init__(self, c_in: int = VARIANTS["sight_month_pers"], hidden=(32, 64), dropout: float = 0.0):
        super().__init__()
        self.body = ConvLSTMNet(c_in - 1, hidden, dropout)
        nn.init.zeros_(self.body.head.weight); nn.init.zeros_(self.body.head.bias)
        self.a = nn.Parameter(torch.ones(NH))
        self.b = nn.Parameter(torch.zeros(NH))

    def forward(self, x):                      # x: (B, T, C, H, W), x[:, :, -1] = persistence map
        p = x[:, -1, -1].clamp(PERS_CLIP, 1 - PERS_CLIP)
        base = self.a[None, :, None, None] * torch.logit(p)[:, None] + self.b[None, :, None, None]
        return base + self.body(x[:, :, :-1].contiguous())


# ------------------------------------------- Wave D draft (docs/PREREGISTRATION_WAVE_D_DRAFT.md): new cores
DECOUPLE = 0.1                         # P: weight of the PredRNN-v2 memory-decoupling loss


class STLSTMCell(nn.Module):
    """Spatio-temporal LSTM cell of PredRNN (Wang et al. 2017): the usual memory c plus a spatio-temporal memory m that
    arrives from the layer below (or, for the first layer, from the top layer of the previous step). A 1x1 adapter maps
    m to this layer's width when the widths differ. Returns the two memory increments for the decoupling loss."""

    def __init__(self, c_in: int, c_hid: int, c_mem_in: int, k: int = 3):
        super().__init__()
        p = k // 2
        self.adapt = nn.Conv2d(c_mem_in, c_hid, 1) if c_mem_in != c_hid else nn.Identity()
        self.conv_x = nn.Conv2d(c_in, 7 * c_hid, k, padding=p)
        self.conv_h = nn.Conv2d(c_hid, 4 * c_hid, k, padding=p)
        self.conv_m = nn.Conv2d(c_hid, 3 * c_hid, k, padding=p)
        self.conv_o = nn.Conv2d(2 * c_hid, c_hid, k, padding=p)
        self.conv_last = nn.Conv2d(2 * c_hid, c_hid, 1)
        self.decouple = nn.Conv2d(c_hid, c_hid, 1, bias=False)     # shared projection used by the v2 decoupling loss

    def forward(self, x, h, c, m):
        m = self.adapt(m)
        ix, fx, gx, ixp, fxp, gxp, ox = torch.chunk(self.conv_x(x), 7, 1)
        ih, fh, gh, oh = torch.chunk(self.conv_h(h), 4, 1)
        im, fm, gm = torch.chunk(self.conv_m(m), 3, 1)
        dc = torch.sigmoid(ix + ih) * torch.tanh(gx + gh)
        c = torch.sigmoid(fx + fh + 1.0) * c + dc
        dm = torch.sigmoid(ixp + im) * torch.tanh(gxp + gm)
        m = torch.sigmoid(fxp + fm + 1.0) * m + dm
        mem = torch.cat([c, m], 1)
        h = torch.sigmoid(ox + oh + self.conv_o(mem)) * torch.tanh(self.conv_last(mem))
        return h, c, m, dc, dm

    def decoupling(self, dc, dm):
        """PredRNN-v2: mean |cosine similarity| between the two memory increments, per channel over space."""
        B, Cc = dc.shape[:2]
        a = F.normalize(self.decouple(dc).reshape(B, Cc, -1), dim=2)
        b = F.normalize(self.decouple(dm).reshape(B, Cc, -1), dim=2)
        return (a * b).sum(2).abs().mean()


class PredRNNNet(nn.Module):
    """PredRNN-v2 core: ST-LSTM layers (default 32, 64 channels, 3x3) with the zigzag spatio-temporal memory and three
    1x1 heads -> logits (B, 3, H, W). Reads observed inputs only (no scheduled sampling). After each forward pass in
    training mode, `aux_loss` holds DECOUPLE x the decoupling loss averaged over layers and steps."""

    def __init__(self, c_in: int = IN_CH, hidden=(32, 64), dropout: float = 0.0):
        super().__init__()
        hidden = tuple(hidden)
        mem_in = (hidden[-1],) + hidden[:-1]
        self.cells = nn.ModuleList([STLSTMCell(a, b, mi) for a, b, mi in zip((c_in,) + hidden[:-1], hidden, mem_in)])
        self.hidden = hidden
        self.drop = nn.Dropout2d(dropout)
        self.head = nn.Conv2d(hidden[-1], NH, 1)
        self.aux_loss = None

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, _, H, W = x.shape
        h = [x.new_zeros(B, c, H, W) for c in self.hidden]
        c = [x.new_zeros(B, c, H, W) for c in self.hidden]
        m = x.new_zeros(B, self.hidden[-1], H, W)
        dec, n = x.new_zeros(()), 0
        for t in range(T):
            inp = x[:, t]
            for i, cell in enumerate(self.cells):
                h[i], c[i], m, dc, dm = cell(inp, h[i], c[i], m)
                if self.training:
                    dec, n = dec + cell.decoupling(dc, dm), n + 1
                inp = h[i]
        self.aux_loss = DECOUPLE * dec / n if n else None
        return self.head(self.drop(h[-1]))


def _gn(ch: int) -> nn.GroupNorm:
    return nn.GroupNorm(min(8, ch), ch)


class _Inception(nn.Module):
    """SimVP translator block: 1x1 reduction, then parallel grouped 3x3 / 5x5 / 7x7 convolutions, summed."""

    def __init__(self, c_in: int, c_out: int):
        super().__init__()
        self.reduce = nn.Conv2d(c_in, c_out, 1)
        g = 8 if c_out % 8 == 0 else 1
        self.branches = nn.ModuleList([nn.Conv2d(c_out, c_out, k, padding=k // 2, groups=g) for k in (3, 5, 7)])
        self.norm, self.skip = _gn(c_out), c_in == c_out

    def forward(self, x):
        y = self.reduce(x)
        y = F.silu(self.norm(sum(b(y) for b in self.branches)))
        return x + y if self.skip else y


class SimVPNet(nn.Module):
    """SimVP-style core (Gao et al. 2022), no recurrence: a per-step encoder (hidden[0] channels, one stride-2 conv,
    28x24 -> 14x12), a translator over the 12 encoded steps stacked as channels (one Inception block per further
    entry of `hidden`, width 2x that entry), and a decoder with a skip from the last step's full-resolution encoding,
    then three 1x1 heads -> logits (B, 3, H, W)."""

    def __init__(self, c_in: int = IN_CH, hidden=(32, 64), dropout: float = 0.0, steps: int = C.SEQ_LEN):
        super().__init__()
        hidden = tuple(hidden)
        w0, widths = hidden[0], [2 * w for w in hidden[1:]]
        self.enc1 = nn.Sequential(nn.Conv2d(c_in, w0, 3, padding=1), _gn(w0), nn.SiLU())
        self.enc2 = nn.Sequential(nn.Conv2d(w0, w0, 3, stride=2, padding=1), _gn(w0), nn.SiLU())
        ins = [steps * w0] + widths[:-1]
        self.trans = nn.Sequential(*[_Inception(a, b) for a, b in zip(ins, widths)])
        self.up = nn.Conv2d(widths[-1], w0, 1)
        self.dec = nn.Sequential(nn.Conv2d(2 * w0, w0, 3, padding=1), _gn(w0), nn.SiLU())
        self.hidden = hidden
        self.drop = nn.Dropout2d(dropout)
        self.head = nn.Conv2d(w0, NH, 1)

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, Cc, H, W = x.shape
        e1 = self.enc1(x.reshape(B * T, Cc, H, W))
        z = self.enc2(e1)
        z = self.trans(z.reshape(B, T * z.shape[1], *z.shape[-2:]))
        z = F.interpolate(self.up(z), size=(H, W), mode="bilinear", align_corners=False)
        skip = e1.reshape(B, T, -1, H, W)[:, -1]
        return self.head(self.drop(self.dec(torch.cat([z, skip], 1))))


class _PersistenceResidual(nn.Module):
    """The residual head of R around any core (`CORE`): logit_h = a_h * logit(clip(P)) + b_h + core correction_h, with
    P the last input channel and the core's head initialised to zero, so an untrained model is exactly persistence."""
    CORE = None

    def __init__(self, c_in: int = VARIANTS["sight_month_pers"], hidden=(32, 64), dropout: float = 0.0):
        super().__init__()
        self.body = self.CORE(c_in - 1, hidden, dropout)
        nn.init.zeros_(self.body.head.weight); nn.init.zeros_(self.body.head.bias)
        self.a = nn.Parameter(torch.ones(NH))
        self.b = nn.Parameter(torch.zeros(NH))

    @property
    def aux_loss(self):
        return getattr(self.body, "aux_loss", None)

    def forward(self, x):
        p = x[:, -1, -1].clamp(PERS_CLIP, 1 - PERS_CLIP)
        base = self.a[None, :, None, None] * torch.logit(p)[:, None] + self.b[None, :, None, None]
        return base + self.body(x[:, :, :-1].contiguous())


class ResidualPredRNNNet(_PersistenceResidual):
    """Wave D draft P: persistence-residual PredRNN-v2."""
    CORE = PredRNNNet


class ResidualSimVPNet(_PersistenceResidual):
    """Wave D draft S: persistence-residual SimVP."""
    CORE = SimVPNet


# ------------------------------------------------------------ per-cell LSTM
class CellLSTMNet(nn.Module):
    """One LSTM shared by all cells; each cell sees only its own 12-step history (no neighbours)."""

    def __init__(self, c_in: int = IN_CH, hidden: int = 32, dropout: float = 0.0):
        super().__init__()
        self.lstm = nn.LSTM(c_in, hidden, batch_first=True)
        self.drop = nn.Dropout(dropout)
        self.head = nn.Linear(hidden, NH)

    def forward(self, x):                      # x: (B, T, C, H, W)
        B, T, Cc, H, W = x.shape
        seq = x.permute(0, 3, 4, 1, 2).reshape(B * H * W, T, Cc)
        out, _ = self.lstm(seq)
        z = self.head(self.drop(out[:, -1]))   # (B*H*W, 3)
        return z.reshape(B, H, W, NH).permute(0, 3, 1, 2)


KINDS = {"convlstm": ConvLSTMNet, "celllstm": CellLSTMNet, "convgru": ConvGRUNet, "unet": UNetSmall,
         "resconvlstm": ResidualConvLSTMNet, "respredrnn": ResidualPredRNNNet, "ressimvp": ResidualSimVPNet}


def pick_device(device: str = None) -> torch.device:
    """Explicit argument, else $AGRI_DEVICE, else CUDA when present, else CPU."""
    return torch.device(device or os.environ.get("AGRI_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu"))


def n_params(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters())


# ------------------------------------------------------------------ data
class OriginData:
    """Per-origin tensors: inputs (T,6,H,W) and labels/masks for the three heads."""

    def __init__(self, S: Samples):
        self.S = S
        self.by_origin: Dict[int, Dict[int, int]] = {}
        for k in range(len(S.origin_idx)):
            self.by_origin.setdefault(int(S.origin_idx[k]), {})[int(S.hor_idx[k])] = k

    def x(self, oi: int, variant: str = "env") -> np.ndarray:
        k = next(iter(self.by_origin[oi].values()))
        return build_input(self.S, k, variant)

    def targets(self, oi: int, allowed: Dict[int, np.ndarray]) -> Tuple[np.ndarray, np.ndarray]:
        """Y, M of shape (3, H, W); M is zero for heads whose label is not allowed at this cut-off."""
        Y = np.zeros((NH, C.N_ROWS, C.N_COLS), np.float32)
        M = np.zeros((NH, C.N_ROWS, C.N_COLS), np.float32)
        for j, k in self.by_origin[oi].items():
            if k in allowed[j]:
                Y[j], M[j] = self.S.Y[k], self.S.M[k]
        return Y, M


def masked_bce(logits, Y, M, pos_weight):
    w = M * (1 + (pos_weight - 1) * Y)
    loss = F.binary_cross_entropy_with_logits(logits, Y, weight=w, reduction="sum")
    return loss / M.sum().clamp(min=1)


def masked_focal(logits, Y, M, pos_weight, gamma: float = 2.0):
    """masked_bce with each known cell scaled by (1 - p_t)^gamma (Lin et al. 2017); gamma = 0 gives masked_bce."""
    bce = F.binary_cross_entropy_with_logits(logits, Y, reduction="none")
    p = torch.sigmoid(logits)
    pt = p * Y + (1 - p) * (1 - Y)
    w = M * (1 + (pos_weight - 1) * Y) * (1 - pt) ** gamma
    return (w * bce).sum() / M.sum().clamp(min=1)


LOSSES = {"bce": masked_bce, "focal": masked_focal}
SIZED = ("convlstm", "convgru", "resconvlstm", "respredrnn", "ressimvp")   # kinds whose widths/depth can be set


def _val_score(P: np.ndarray, Y: np.ndarray, M: np.ndarray) -> float:
    scores = []
    for j in range(NH):
        m = M[:, j].astype(bool)
        y = Y[:, j][m]
        if m.sum() and 0 < y.sum() < len(y):
            scores.append(average_precision_score(y, P[:, j][m]))
    return float(np.mean(scores)) if scores else 0.0


class NeuralRisk:
    """Fit on all heads at once for one rolling cut-off; predict any (origin, horizon)."""

    def __init__(self, kind: str = "convlstm", epochs: int = 30, patience: int = 6, lr: float = 2e-3,
                 weight_decay: float = 1e-4, batch: int = 8, val_frac: float = 0.2, seed: int = 0,
                 dropout: float = 0.1, max_pos_weight: float = 10.0, verbose: bool = False,
                 variant: str = "env", device: str = None, hidden=None, loss: str = "bce"):
        self.kind, self.epochs, self.patience, self.lr = kind, epochs, patience, lr
        self.wd, self.batch, self.val_frac, self.seed = weight_decay, batch, val_frac, seed
        self.dropout, self.max_pw, self.verbose = dropout, max_pos_weight, verbose
        self.variant = variant
        self.device = pick_device(device)
        self.hidden, self.loss = (tuple(hidden) if hidden else None), loss
        self.net = None
        self.log: List[str] = []

    def _new(self):
        torch.manual_seed(self.seed)
        kw = dict(c_in=VARIANTS[self.variant], dropout=self.dropout)
        if self.hidden and self.kind in SIZED:
            kw["hidden"] = self.hidden
        return KINDS[self.kind](**kw)

    def fit(self, D: OriginData, cutoff: date, warm: "NeuralRisk" = None):
        S = D.S
        allowed = {j: set(R.train_indices(S, j, cutoff).tolist()) for j in range(NH)}
        origins = sorted({int(S.origin_idx[k]) for j in range(NH) for k in allowed[j]},
                         key=lambda oi: S.origins[oi])
        n_val = max(3, int(round(self.val_frac * len(origins))))
        va, tr = origins[-n_val:], origins[:-n_val]
        # embargo: a training head may not look at labels from windows overlapping the validation period
        v_start = min(S.tw_start[k] for oi in va for j, k in D.by_origin[oi].items() if k in allowed[j])
        allowed_tr = {j: {k for k in allowed[j] if S.tw_end[k] <= v_start} for j in range(NH)}
        dev = self.device
        Xtr = torch.tensor(np.stack([D.x(oi, self.variant) for oi in tr])).to(dev)
        tgt = [D.targets(oi, allowed_tr) for oi in tr]
        Ytr = torch.tensor(np.stack([t[0] for t in tgt])).to(dev)
        Mtr = torch.tensor(np.stack([t[1] for t in tgt])).to(dev)
        Xva = torch.tensor(np.stack([D.x(oi, self.variant) for oi in va])).to(dev)
        tv = [D.targets(oi, allowed) for oi in va]
        Yva = np.stack([t[0] for t in tv]); Mva = np.stack([t[1] for t in tv])
        n_pos = float((Ytr * Mtr).sum()); n_neg = float(Mtr.sum()) - n_pos
        pw = float(min(self.max_pw, max(1.0, n_neg / max(n_pos, 1.0))))
        net = self._new().to(dev)
        if warm is not None and warm.net is not None:
            net.load_state_dict(warm.net.state_dict())
        opt = torch.optim.AdamW(net.parameters(), lr=self.lr, weight_decay=self.wd)
        rng = np.random.RandomState(self.seed)
        best, best_state, bad = -1.0, None, 0
        for ep in range(self.epochs):
            net.train()
            perm = rng.permutation(len(tr))
            tot = 0.0
            for b in range(0, len(perm), self.batch):
                ix = perm[b:b + self.batch]
                opt.zero_grad()
                loss = LOSSES[self.loss](net(Xtr[ix]), Ytr[ix], Mtr[ix], pw)
                aux = getattr(net, "aux_loss", None)          # PredRNN-v2 decoupling loss; None for other models
                if aux is not None:
                    loss = loss + aux
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step()
                tot += float(loss.detach()) * len(ix)
            net.eval()
            with torch.no_grad():
                Pv = torch.sigmoid(net(Xva)).cpu().numpy()
            sc = _val_score(Pv, Yva, Mva)
            self.log.append(f"ep{ep} loss {tot / len(tr):.4f} val-PRAUC {sc:.3f}")
            if self.verbose:
                print("   ", self.log[-1], flush=True)
            if sc > best:
                best, bad = sc, 0
                best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
            else:
                bad += 1
                if bad >= self.patience:
                    break
        net.load_state_dict(best_state)
        net.eval()
        self.net, self.best_val, self.epochs_run, self.n_train_origins = net, best, ep + 1, len(tr)
        return self

    def predict(self, D: OriginData, sample_ids: np.ndarray) -> np.ndarray:
        """Risk maps (n, H, W) for samples (each uses the head of its own horizon)."""
        S = D.S
        out = np.zeros((len(sample_ids), C.N_ROWS, C.N_COLS), np.float32)
        with torch.no_grad():
            for i, k in enumerate(sample_ids):
                x = torch.tensor(build_input(S, k, self.variant))[None].to(self.device)
                P = torch.sigmoid(self.net(x))[0].cpu().numpy()
                out[i] = P[int(S.hor_idx[k])]
        return out
