"""Wave D decision rules in compare_models.decide (docs/PREREGISTRATION.md, section D.5)."""
import compare_models as CM


def _rows():
    rows = [dict(code="P", h=h, n=1, mean=0.50) for h in (28, 42, 56)]
    for code, p, mean in (("R*", 0.0, 0.55), ("M", 0.9, 0.45), ("P*", 0.001, 0.56), ("S*", 0.5, 0.48), ("L", 1.0, 0.40)):
        for h in (28, 42, 56):
            r = dict(code=code, h=h, n=5, mean=mean, p=p)
            if code in CM.VS_RSTAR:
                r.update(r_mean=0.55, r_p=0.0 if code == "P*" else 0.9)
            rows.append(r)
    return rows


def test_families_have_the_registered_sizes():
    assert len(CM.FAMILY_C) * 3 == 21 and len(CM.FAMILY) * 3 == 30 and len(CM.VS_RSTAR) * 3 == 9


def test_decide_applies_both_rules():
    rows = _rows()
    n = CM.decide(rows)
    assert n == 15                                     # the 5 models present here, 3 horizons each
    by = {(r["code"], r["h"]): r for r in rows}
    assert by[("R*", 28)]["beats"] and by[("R*", 28)]["beats21"]
    assert by[("P*", 42)]["beats"] and "beats21" not in by[("P*", 42)]       # Wave D models are not in the old family
    assert not by[("M", 56)]["beats"] and not by[("S*", 28)]["beats"]
    assert by[("P*", 28)]["improves"]                  # mean above R*'s and p = 0 against R*
    assert not by[("S*", 28)]["improves"] and not by[("L", 28)]["improves"]
    assert "improves" not in by[("R*", 28)]


def test_improving_needs_a_higher_seed_mean():
    rows = _rows()
    for r in rows:
        if r["code"] == "P*":
            r["mean"] = 0.54                           # ensemble wins (p = 0) but the seed mean is below R*'s
    CM.decide(rows)
    assert not any(r.get("improves") for r in rows if r["code"] == "P*")
