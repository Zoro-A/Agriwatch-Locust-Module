"""Run the pre-registered rolling-origin jobs (docs/PREREGISTRATION.md), locally or on Kaggle GPUs.

python run_jobs.py --list --wave C1             # show every job of a wave and whether it is finished
python run_jobs.py --wave A --workers 1         # local CPU, one run at a time
python run_jobs.py --wave all --per-gpu 2       # every visible GPU gets 2 runs at a time (Kaggle T4 x2 -> 4)
python run_jobs.py --smoke                      # 1 refit x 2 epochs per model kind, to check a new machine

Waves: A (finish the mid-term design), B (G, U, R), C1 (Wave C tuning grid on the 2015-2016 development period),
C2 (the configurations frozen from C1, seeds 0-4, on the 2019-2020 test; needs output/tune/frozen.json).
D1 / D2: the same for the Wave D cores P and S (docs/PREREGISTRATION.md, Wave D); D2 needs their frozen configs.
The Wave D ablation L (LightGBM residual) is not a neural job: run_rolling_gbm.py.
Each job is one `run_rolling_nn.py`. A job whose result CSV exists is skipped, and an interrupted job resumes from its
checkpoint, so the command can simply be run again.
"""
import argparse, os, subprocess, sys, time
import tuning as T

WAVE_A = [("any", "celllstm", 1), ("any", "celllstm", 2),
          ("breeding", "convlstm", 0), ("breeding", "convlstm", 1), ("breeding", "convlstm", 2),
          ("breeding", "celllstm", 1), ("breeding", "celllstm", 2)]
WAVE_B = [(t, k, s) for t in ("any", "breeding") for k in ("convgru", "unet", "resconvlstm") for s in (0, 1, 2)]


def job(target, kind, seed, period="test", cfg=None):
    return dict(target=target, kind=kind, seed=seed, period=period, cfg=cfg, variant=T.variant_of(kind),
                tag=T.run_tag(target, kind, T.variant_of(kind), seed, period, cfg))


def jobs(wave):
    if wave in ("A", "B"):
        return [job(*j) for j in (WAVE_A if wave == "A" else WAVE_B)]
    if wave == "all":
        return jobs("A") + jobs("B")
    if wave == "C1":       # every config, both dev seeds; the Wave B setting first so the control finishes early
        cfgs = [T.DEFAULT] + [c for c in T.GRID if c != T.DEFAULT]
        return [job("any", k, s, "dev", c) for c in cfgs for k in T.KINDS for s in T.SEEDS_DEV]
    if wave == "C2":
        fz = T.frozen()
        if not fz:
            sys.exit("no output/tune/frozen.json yet: run select_configs.py on the C1 results first")
        return [job("any", k, s, "test", fz[k]) for k in T.KINDS for s in T.SEEDS_FINAL]
    if wave in ("D1", "D2"):
        if not T.wave_d_registered():
            sys.exit("Wave D is not in docs/PREREGISTRATION.md: it must be registered and committed before any run")
        if wave == "D1":   # P and S on the Wave C grid and dev seeds
            cfgs = [T.DEFAULT] + [c for c in T.GRID if c != T.DEFAULT]
            return [job("any", k, s, "dev", c) for c in cfgs for k in T.KINDS_D for s in T.SEEDS_DEV]
        fz = T.frozen()
        if not all(k in fz for k in T.KINDS_D):
            sys.exit("no frozen Wave D configs yet: run select_configs.py --wave D on the D1 results and commit it first")
        return [job("any", k, s, "test", fz[k]) for k in T.KINDS_D for s in T.SEEDS_FINAL]
    raise SystemExit(f"unknown wave {wave}")


def done(j):
    return os.path.exists(f"{T.out_dir(j['period'])}/rolling_nn_{j['tag']}.csv")


def command(j):
    cmd = [sys.executable, "run_rolling_nn.py", j["target"], j["kind"], j["variant"], str(j["seed"])]
    if j["cfg"]:
        cmd += ["--cfg", j["cfg"]]
    if j["period"] != "test":
        cmd += ["--period", j["period"]]
    return cmd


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
    for kind in ("convlstm", "celllstm", "convgru", "unet", "resconvlstm") + T.KINDS_D:
        m = N.NeuralRisk(kind, epochs=2, variant=T.variant_of(kind))
        t0 = time.time(); m.fit(D, cut)
        print(f"  {kind:12s} {(time.time() - t0) / m.epochs_run:6.1f}s/epoch  val PR-AUC {m.best_val:.3f}", flush=True)
    big = N.NeuralRisk("resconvlstm", epochs=2, variant="sight_month_pers", **{k: v for k, v in
                       T.settings("w3-long-lo-focal").items() if k in ("hidden", "lr", "loss")})
    t0 = time.time(); big.fit(D, cut)
    print(f"  largest grid config (w3, focal) {(time.time() - t0) / big.epochs_run:6.1f}s/epoch", flush=True)
    if T.wave_d_registered():
        for kind in T.KINDS_D:
            m = N.NeuralRisk(kind, epochs=2, variant=T.variant_of(kind), hidden=T.settings("w3-long-lo-focal")["hidden"])
            t0 = time.time(); m.fit(D, cut)
            print(f"  {kind} largest grid config (w3) {(time.time() - t0) / m.epochs_run:6.1f}s/epoch", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default="all", choices=["A", "B", "all", "C1", "C2", "D1", "D2"])
    ap.add_argument("--workers", type=int, default=None, help="parallel runs on CPU (default 1)")
    ap.add_argument("--per-gpu", type=int, default=2, help="parallel runs per GPU")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    os.makedirs("logs", exist_ok=True)
    if a.smoke:
        return smoke()
    if a.list:
        js = jobs(a.wave)
        for j in js:
            print(f"{'done   ' if done(j) else 'pending'} {j['tag']}")
        print(f"{sum(map(done, js))}/{len(js)} done")
        return
    todo = [j for j in jobs(a.wave) if not done(j)]
    ng = gpu_count()
    slots = [str(g) for g in range(ng) for _ in range(a.per_gpu)] if ng and a.workers is None else [None] * (a.workers or 1)
    print(f"{len(todo)} jobs to run on {len(slots)} slot(s) ({ng} GPU(s))", flush=True)
    running, t0, ok, failed = {}, time.time(), 0, 0
    while todo or running:
        if failed >= 4 and ok == 0:          # fail fast: a systematic error should cost minutes, not the whole wave
            for p, j, log, ts in running.values():
                p.kill(); log.close()
            sys.exit("the first 4 finished jobs all failed; stopping. See logs/nn_*.log")
        for slot in [s for s in range(len(slots)) if s not in running]:
            if not todo:
                break
            j = todo.pop(0)
            env = dict(os.environ, OMP_NUM_THREADS="1" if ng else os.environ.get("OMP_NUM_THREADS", "4"))
            if slots[slot] is not None:
                env.update(CUDA_VISIBLE_DEVICES=slots[slot], AGRI_DEVICE="cuda")
            log = open(f"logs/nn_{j['tag']}.log", "a")
            p = subprocess.Popen(command(j), stdout=log, stderr=subprocess.STDOUT, env=env)
            running[slot] = (p, j, log, time.time())
            print(f"[{time.time() - t0:7.0f}s] start {j['tag']} on {'GPU ' + slots[slot] if slots[slot] else 'CPU'}", flush=True)
        for slot, (p, j, log, ts) in list(running.items()):
            if p.poll() is not None:
                log.close(); del running[slot]
                good = p.returncode == 0 and done(j)
                ok, failed = ok + good, failed + (not good)
                state = "ok" if good else f"FAILED (exit {p.returncode}, see logs/nn_{j['tag']}.log)"
                print(f"[{time.time() - t0:7.0f}s] {state} {j['tag']} in {(time.time() - ts) / 60:.1f} min", flush=True)
        time.sleep(5)
    left = [j for j in jobs(a.wave) if not done(j)]
    print("all jobs finished" if not left else f"{len(left)} jobs did not finish", flush=True)


if __name__ == "__main__":
    main()
