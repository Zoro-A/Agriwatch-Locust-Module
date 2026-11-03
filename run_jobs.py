"""Run the pre-registered rolling-origin jobs (docs/PREREGISTRATION.md), locally or on Kaggle GPUs.

python run_jobs.py --list                       # show every job and whether it is finished
python run_jobs.py --wave A --workers 1         # local CPU, one run at a time
python run_jobs.py --wave all --per-gpu 2       # every visible GPU gets 2 runs at a time (Kaggle T4 x2 -> 4)
python run_jobs.py --smoke                      # 1 refit x 2 epochs per model kind, to check a new machine

Each job is one `run_rolling_nn.py target kind variant seed`. A job whose result CSV exists is skipped, and an
interrupted job resumes from output/ckpt_<tag>.pkl, so the command can simply be run again.
"""
import argparse, os, subprocess, sys, time

WAVE_A = [("any", "celllstm", 1), ("any", "celllstm", 2),
          ("breeding", "convlstm", 0), ("breeding", "convlstm", 1), ("breeding", "convlstm", 2),
          ("breeding", "celllstm", 1), ("breeding", "celllstm", 2)]
WAVE_B = [(t, k, s) for t in ("any", "breeding") for k in ("convgru", "unet", "resconvlstm") for s in (0, 1, 2)]


def variant_of(kind):
    return "sight_month_pers" if kind == "resconvlstm" else "sight_month"


def tag(t, k, s):
    return f"{t}_{k}_{variant_of(k)}_s{s}"


def jobs(wave):
    return {"A": WAVE_A, "B": WAVE_B, "all": WAVE_A + WAVE_B}[wave]


def done(j):
    return os.path.exists(f"output/rolling_nn_{tag(*j)}.csv")


def gpu_count():
    try:
        import torch
        return torch.cuda.device_count()
    except Exception:
        return 0


def smoke():
    """One refit with 2 epochs per kind on the real data: catches a broken environment in minutes."""
    import torch
    import nn_models as N, rolling as R
    from dataset import Samples
    S = Samples("any", include_all=True); D = N.OriginData(S)
    cut = S.origin_date[R.eval_indices(S, 0)[0]]
    print("device:", N.pick_device(), "| torch", torch.__version__,
          "| GPUs:", [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())], flush=True)
    for kind in ("convlstm", "celllstm", "convgru", "unet", "resconvlstm"):
        m = N.NeuralRisk(kind, epochs=2, variant=variant_of(kind))
        t0 = time.time(); m.fit(D, cut)
        print(f"  {kind:12s} {(time.time() - t0) / m.epochs_run:6.1f}s/epoch  val PR-AUC {m.best_val:.3f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default="all", choices=["A", "B", "all"])
    ap.add_argument("--workers", type=int, default=None, help="parallel runs on CPU (default 1)")
    ap.add_argument("--per-gpu", type=int, default=2, help="parallel runs per GPU")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    os.makedirs("logs", exist_ok=True)
    if a.smoke:
        return smoke()
    todo = [j for j in jobs(a.wave) if not done(j)]
    if a.list:
        for j in jobs(a.wave):
            print(f"{'done   ' if done(j) else 'pending'} {tag(*j)}")
        return
    ng = gpu_count()
    slots = [str(g) for g in range(ng) for _ in range(a.per_gpu)] if ng and a.workers is None else [None] * (a.workers or 1)
    print(f"{len(todo)} jobs to run on {len(slots)} slot(s) ({ng} GPU(s))", flush=True)
    running, t0 = {}, time.time()
    while todo or running:
        for slot in [s for s in range(len(slots)) if s not in running]:
            if not todo:
                break
            j = todo.pop(0)
            env = dict(os.environ, OMP_NUM_THREADS="1" if ng else os.environ.get("OMP_NUM_THREADS", "4"))
            if slots[slot] is not None:
                env.update(CUDA_VISIBLE_DEVICES=slots[slot], AGRI_DEVICE="cuda")
            log = open(f"logs/nn_{tag(*j)}.log", "a")
            p = subprocess.Popen([sys.executable, "run_rolling_nn.py", j[0], j[1], variant_of(j[1]), str(j[2])],
                                 stdout=log, stderr=subprocess.STDOUT, env=env)
            running[slot] = (p, j, log, time.time())
            print(f"[{time.time() - t0:7.0f}s] start {tag(*j)} on {'GPU ' + slots[slot] if slots[slot] else 'CPU'}", flush=True)
        for slot, (p, j, log, ts) in list(running.items()):
            if p.poll() is not None:
                log.close(); del running[slot]
                state = "ok" if p.returncode == 0 and done(j) else f"FAILED (exit {p.returncode}, see logs/nn_{tag(*j)}.log)"
                print(f"[{time.time() - t0:7.0f}s] {state} {tag(*j)} in {(time.time() - ts) / 60:.1f} min", flush=True)
        time.sleep(5)
    print("all jobs finished" if not [j for j in jobs(a.wave) if not done(j)] else "some jobs did not finish", flush=True)


if __name__ == "__main__":
    main()
