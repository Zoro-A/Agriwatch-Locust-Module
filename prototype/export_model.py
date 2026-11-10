"""Export the final rolling refit of one model (one or more seeds) from run checkpoints into a standalone .pt file.

python prototype/export_model.py output/ckpt_any_resconvlstm_sight_month_pers_w2-short-lo-bce_s{0,1,2,3,4}.pkl
python prototype/export_model.py output/ckpt_any_convlstm_sight_month_s1.pkl          # older single-seed export

Each checkpoint holds the network from the LAST refit (all labels known at its cut-off). Several seeds of the same
model and configuration become one ensemble: the prototype averages their risk maps, which is the seed ensemble the
pre-registered rule scored. Output: prototype/model/<tag without the seed>.pt.
"""
import os, pickle, re, sys
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import tuning as T

NAMES = {"convlstm": ("M", "ConvLSTM"), "convgru": ("G", "ConvGRU"), "unet": ("U", "Small U-Net"),
         "celllstm": ("B3", "Per-cell LSTM"), "resconvlstm": ("R", "Persistence-residual ConvLSTM")}
TAG = re.compile(r"ckpt_(any|breeding)_(\w+?)_(sight_month_pers|sight_month|sight|env)(?:_(\w\d-\w+-\w+-\w+))?_s(\d+)\.pkl$")


def export(paths, out_dir=os.path.join(HERE, "model")):
    members, heads = [], set()
    for p in sorted(paths):
        m = TAG.search(os.path.basename(p))
        assert m, f"not a run checkpoint: {p}"
        target, kind, variant, cfg, seed = m[1], m[2], m[3], m[4], int(m[5])
        st = pickle.load(open(p, "rb"))
        assert st["next"] == 8, f"{p}: run not finished, next refit index is {st['next']}"
        c = re.search(r"cutoff (\d{4}-\d{2}-\d{2}).*best val PR-AUC ([0-9.]+)", st["log"][-1])
        heads.add((target, kind, variant, cfg, c.group(1)))
        members.append(dict(seed=seed, state=st["state"], best_val=float(c.group(2))))
    assert len(heads) == 1, f"checkpoints mix models, configurations or cut-offs: {heads}"
    target, kind, variant, cfg, cutoff = heads.pop()
    hidden = T.settings(cfg)["hidden"] if cfg else None
    code, label = NAMES[kind]
    code += "*" if cfg else ""
    name = f"{label}{f', tuned {cfg}' if cfg else ''}" + (f", {len(members)}-seed ensemble" if len(members) > 1 else "")
    tag = f"{target}_{kind}_{variant}" + (f"_{cfg}" if cfg else "")
    out = os.path.join(out_dir, f"{tag}.pt")
    os.makedirs(out_dir, exist_ok=True)
    torch.save(dict(kind=kind, variant=variant, target=target, cfg=cfg, hidden=hidden, code=code, name=name,
                    cutoff=cutoff, members=members), out)
    print("saved", out, "|", name, "| cut-off", cutoff, "| seeds", [m["seed"] for m in members])
    return out


if __name__ == "__main__":
    export(sys.argv[1:])
