"""Wave C (docs/PREREGISTRATION.md, section C): the development period, the tuning grid and run naming.

A config id is "{width}{depth}-{length}-{lr}-{loss}", e.g. "w3-long-lo-focal"; "s2-short-hi-bce" is the Wave B setting.
"""
import itertools, json, os
from datetime import date

DEV_START, DEV_END = date(2015, 1, 1), date(2016, 12, 31)
KINDS = ("resconvlstm", "convlstm", "convgru")
KINDS_D = ("respredrnn", "ressimvp")          # Wave D draft (docs/PREREGISTRATION_WAVE_D_DRAFT.md); not registered yet
SEEDS_DEV, SEEDS_FINAL = (0, 1), (0, 1, 2, 3, 4)
WIDTH = {"s": (32, 64), "w": (64, 128)}
LENGTH = {"short": (30, 12, 6), "long": (60, 24, 10)}       # epochs at the first refit, at later refits, patience
LR = {"hi": 2e-3, "lo": 5e-4}
LOSS = ("bce", "focal")
DEFAULT = "s2-short-hi-bce"
GRID = [f"{w}{d}-{n}-{r}-{l}" for w, d, n, r, l in itertools.product(WIDTH, (2, 3), LENGTH, LR, LOSS)]
FROZEN = "output/tune/frozen.json"


def settings(cfg: str) -> dict:
    """Config id -> NeuralRisk / schedule settings."""
    arch, length, lr, loss = cfg.split("-")
    w, depth = WIDTH[arch[0]], int(arch[1:])
    hidden = w if depth == 2 else w + (w[-1],)
    first, nxt, patience = LENGTH[length]
    return dict(hidden=hidden, epochs_first=first, epochs_next=nxt, patience=patience, lr=LR[lr], loss=loss)


def variant_of(kind: str) -> str:
    return "sight_month_pers" if kind.startswith("res") else "sight_month"     # every persistence-residual model


def run_tag(target, kind, variant, seed, period="test", cfg=None) -> str:
    """File tag of one rolling run; untuned test runs keep their original names."""
    if cfg is None:
        base = f"{target}_{kind}" + ("" if variant == "env" and seed == 0 else f"_{variant}_s{seed}")
    else:
        base = f"{target}_{kind}_{variant}_{cfg}_s{seed}"
    return "dev_" + base if period == "dev" else base


def out_dir(period: str) -> str:
    return "output/tune" if period == "dev" else "output"


def wave_d_registered(path: str = "docs/PREREGISTRATION.md") -> bool:
    """Wave D may only run once its plan is in the committed pre-registration (a "# Wave D" heading)."""
    return os.path.exists(path) and any(l.startswith("# Wave D") for l in open(path, encoding="utf-8"))


def frozen() -> dict:
    """The configurations chosen on the development period ({kind: cfg}); empty before selection."""
    return json.load(open(FROZEN)) if os.path.exists(FROZEN) else {}
