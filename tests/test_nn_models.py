from datetime import date
import numpy as np
import torch
import pytest

import config as C
import nn_models as N


def test_param_counts_match_report():
    assert N.n_params(N.ConvLSTMNet()) == 43_904 + 221_440 + 195 == 265_539


@pytest.mark.parametrize("cls", [N.ConvLSTMNet, N.CellLSTMNet])
def test_output_shape(cls):
    y = cls()(torch.zeros(2, C.SEQ_LEN, 6, C.N_ROWS, C.N_COLS))
    assert y.shape == (2, 3, C.N_ROWS, C.N_COLS)


def test_masked_loss_ignores_unknown_cells():
    z = torch.randn(1, 3, 4, 4)
    Y = (torch.rand(1, 3, 4, 4) > .5).float()
    M = torch.zeros_like(Y); M[0, 0, 0, 0] = 1
    a = N.masked_bce(z, Y, M, 3.0)
    z2 = z.clone(); z2[0, 1:] += 100          # changing masked-out cells must not change the loss
    assert torch.isclose(a, N.masked_bce(z2, Y, M, 3.0))


def test_convlstm_cell_is_translation_equivariant_for_constant_input():
    torch.manual_seed(0)
    m = N.ConvLSTMNet().eval()
    y = m(torch.ones(1, 3, 6, 10, 10))
    assert torch.allclose(y[0, :, 5, 5], y[0, :, 4, 5], atol=1e-4)    # interior cells identical


def test_fit_uses_no_future_labels():
    from dataset import Samples
    import rolling as R
    S = Samples("any", include_all=True)
    D = N.OriginData(S)
    cut = date(2019, 6, 1)
    for j in range(3):
        for k in R.train_indices(S, j, cut):
            assert S.tw_end[k] <= cut


def test_input_variants_shapes_and_no_future_sightings():
    from dataset import Samples
    S = Samples("any", include_all=True)
    k = len(S.origin_idx) // 2
    for v, c in N.VARIANTS.items():
        x = N.build_input(S, k, v)
        assert x.shape == (C.SEQ_LEN, c, C.N_ROWS, C.N_COLS) and np.isfinite(x).all()
    # the last input step must end on or before the forecast origin
    assert str(S.step_end[S.win_stop[k] - 1]) <= str(S.origin_date[k])


# ---- pre-registered follow-up models (docs/PREREGISTRATION.md)
@pytest.mark.parametrize("kind", ["convgru", "unet", "resconvlstm"])
def test_new_models_output_shape(kind):
    c = N.VARIANTS["sight_month_pers" if kind == "resconvlstm" else "sight_month"]
    m = N.KINDS[kind](c_in=c).eval()
    x = torch.rand(2, C.SEQ_LEN, c, C.N_ROWS, C.N_COLS)
    assert m(x).shape == (2, 3, C.N_ROWS, C.N_COLS)


def test_residual_model_starts_as_calibrated_persistence():
    m = N.ResidualConvLSTMNet().eval()
    x = torch.rand(1, C.SEQ_LEN, N.VARIANTS["sight_month_pers"], C.N_ROWS, C.N_COLS)
    p = x[0, -1, -1].clamp(N.PERS_CLIP, 1 - N.PERS_CLIP)
    out = torch.sigmoid(m(x))[0]
    for j in range(3):                         # a = 1, b = 0, zero correction -> the clipped persistence map
        assert torch.allclose(out[j], p, atol=1e-5)


def test_persistence_channel_matches_the_baseline_rule():
    from dataset import Samples
    from baselines import Persistence
    for target, ch in (("any", 0), ("breeding", 1)):
        S = Samples(target, include_all=True)
        k = len(S.origin_idx) // 2
        x = N.build_input(S, k, "sight_month_pers")
        ref = Persistence(ch).predict(S, [k])[0]
        assert np.allclose(x[:, -1], ref[None], atol=1e-6)      # same map at every step, from past sightings only


def test_device_selection_and_override(monkeypatch):
    assert N.NeuralRisk(device="cpu").device.type == "cpu"
    monkeypatch.setenv("AGRI_DEVICE", "cpu")
    assert N.pick_device().type == "cpu"


# ---- Wave C (tuning on 2015-2016)
def test_default_settings_still_match_wave_b_models():
    import tuning as T
    st = T.settings(T.DEFAULT)
    assert st == dict(hidden=(32, 64), epochs_first=30, epochs_next=12, patience=6, lr=2e-3, loss="bce")
    assert N.n_params(N.ConvLSTMNet(c_in=6, hidden=st["hidden"])) == 265_539


@pytest.mark.parametrize("kind", ["convlstm", "convgru", "resconvlstm"])
@pytest.mark.parametrize("cfg", ["s3-short-hi-bce", "w2-long-lo-focal", "w3-long-lo-focal"])
def test_tuned_models_build_and_run(kind, cfg):
    import tuning as T
    m = N.NeuralRisk(kind, variant=T.variant_of(kind), device="cpu", hidden=T.settings(cfg)["hidden"])._new().eval()
    x = torch.rand(1, C.SEQ_LEN, N.VARIANTS[T.variant_of(kind)], C.N_ROWS, C.N_COLS)
    assert m(x).shape == (1, 3, C.N_ROWS, C.N_COLS)
    depth = int(cfg[1])
    cells = m.body.cells if kind == "resconvlstm" else m.cells
    assert len(cells) == depth


def test_focal_loss_reduces_to_bce_and_downweights_easy_cells():
    z = torch.randn(1, 3, 5, 5); Y = (torch.rand(1, 3, 5, 5) > .5).float(); M = torch.ones_like(Y)
    assert torch.isclose(N.masked_focal(z, Y, M, 3.0, gamma=0.0), N.masked_bce(z, Y, M, 3.0))
    assert N.masked_focal(z, Y, M, 3.0) < N.masked_bce(z, Y, M, 3.0)


def test_dev_period_never_reaches_the_test_years():
    from dataset import Samples
    import rolling as R, tuning as T
    S = Samples("any", include_all=True)
    for j in range(3):
        ev = R.eval_indices(S, j, T.DEV_START, T.DEV_END)
        assert len(ev) > 30
        assert all(T.DEV_START <= S.tw_start[k] and S.tw_end[k].year <= 2017 for k in ev)
        last_cut = S.origin_date[ev[-1]]
        assert all(S.tw_end[k] <= last_cut for k in R.train_indices(S, j, last_cut))   # labels end by the cut-off
        assert last_cut.year <= 2016


def test_run_tags_keep_old_names_and_separate_dev():
    import tuning as T
    assert T.run_tag("any", "convlstm", "sight_month", 1) == "any_convlstm_sight_month_s1"
    assert T.run_tag("any", "convlstm", "env", 0) == "any_convlstm"
    assert T.run_tag("any", "convgru", "sight_month", 0, "dev", "w3-long-lo-focal") == "dev_any_convgru_sight_month_w3-long-lo-focal_s0"
    assert T.out_dir("dev") == "output/tune" and T.out_dir("test") == "output"


# ---- Wave D (docs/PREREGISTRATION.md, registered 16 Dec 2026)
@pytest.mark.parametrize("kind", ["respredrnn", "ressimvp"])
@pytest.mark.parametrize("cfg", ["s2-short-hi-bce", "w3-long-lo-focal"])
def test_wave_d_models_build_and_run(kind, cfg):
    import tuning as T
    assert T.variant_of(kind) == "sight_month_pers"
    m = N.NeuralRisk(kind, variant=T.variant_of(kind), device="cpu", hidden=T.settings(cfg)["hidden"])._new().eval()
    x = torch.rand(2, C.SEQ_LEN, N.VARIANTS["sight_month_pers"], C.N_ROWS, C.N_COLS)
    assert m(x).shape == (2, 3, C.N_ROWS, C.N_COLS)
    assert m.body.hidden == T.settings(cfg)["hidden"]


@pytest.mark.parametrize("cls", [N.ResidualPredRNNNet, N.ResidualSimVPNet])
def test_wave_d_residual_models_start_as_calibrated_persistence(cls):
    m = cls().eval()
    x = torch.rand(1, C.SEQ_LEN, N.VARIANTS["sight_month_pers"], C.N_ROWS, C.N_COLS)
    p = x[0, -1, -1].clamp(N.PERS_CLIP, 1 - N.PERS_CLIP)
    out = torch.sigmoid(m(x))[0]
    for j in range(3):
        assert torch.allclose(out[j], p, atol=1e-5)


def test_predrnn_decoupling_loss_only_in_training_and_bounded():
    m = N.ResidualPredRNNNet(hidden=(16, 32))
    x = torch.rand(2, C.SEQ_LEN, N.VARIANTS["sight_month_pers"], C.N_ROWS, C.N_COLS)
    m.train(); m(x)
    aux = m.aux_loss
    assert aux is not None and 0 <= float(aux.detach()) <= N.DECOUPLE + 1e-6     # mean |cosine| <= 1
    aux.backward()                                                    # it reaches the core's weights
    assert m.body.cells[0].decouple.weight.grad is not None
    m.eval(); m(x)
    assert m.aux_loss is None


def test_predrnn_memory_flows_between_steps():
    """The zigzag memory makes the first layer at step t depend on the top layer at step t-1: changing only the first
    input step must change the output, which a model that reset its memory each step would not show via the m path."""
    torch.manual_seed(0)
    net = N.PredRNNNet(c_in=4, hidden=(8, 8)).eval()
    torch.nn.init.normal_(net.head.weight)
    x = torch.rand(1, C.SEQ_LEN, 4, C.N_ROWS, C.N_COLS)
    y = x.clone(); y[:, 0] += 1.0
    assert not torch.allclose(net(x), net(y))


def test_simvp_uses_the_whole_sequence():
    torch.manual_seed(0)
    net = N.SimVPNet(c_in=4, hidden=(8, 8)).eval()
    torch.nn.init.normal_(net.head.weight)
    x = torch.rand(1, C.SEQ_LEN, 4, C.N_ROWS, C.N_COLS)
    y = x.clone(); y[:, 0] += 1.0                       # only the oldest step changes
    assert not torch.allclose(net(x), net(y))


def test_wave_d_jobs_refuse_to_run_before_registration(tmp_path, monkeypatch):
    import tuning as T
    import run_jobs
    doc = tmp_path / "PREREGISTRATION.md"
    doc.write_text("# Pre-registration\n## 1. Question\n", encoding="utf-8")
    assert not T.wave_d_registered(str(doc))
    doc.write_text("# Pre-registration\n# Wave D: new cores\n", encoding="utf-8")
    assert T.wave_d_registered(str(doc))
    monkeypatch.setattr(T, "wave_d_registered", lambda path="docs/PREREGISTRATION.md": False)
    with pytest.raises(SystemExit):
        run_jobs.jobs("D1")
    monkeypatch.setattr(T, "wave_d_registered", lambda path="docs/PREREGISTRATION.md": True)
    js = run_jobs.jobs("D1")
    assert len(js) == len(T.KINDS_D) * len(T.GRID) * len(T.SEEDS_DEV) == 128
    assert all(j["period"] == "dev" and j["variant"] == "sight_month_pers" for j in js)


def test_wave_d_is_registered_and_every_kind_has_a_run_name():
    """Wave D is in the committed pre-registration (16 Dec 2026), and the rolling runner can name each Wave D model."""
    import tuning as T
    assert T.wave_d_registered()
    src = open("run_rolling_nn.py", encoding="utf-8").read()
    for kind in T.KINDS_D:
        assert f'"{kind}":' in src
