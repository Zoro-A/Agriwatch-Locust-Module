"""Kaggle entry point: unpack the AgriWatch bundle, check the GPUs, run the pre-registered jobs, zip the results.

Use as the code of a Kaggle notebook (paste this file into one cell, or push it as a script kernel). Settings:
Accelerator "GPU T4 x2", Internet off is fine, attach the dataset made by kaggle/make_bundle.py. To resume after a
time-out, also attach the previous run's output (agriwatch_results.zip): finished jobs are skipped and interrupted
ones continue from their checkpoints. Set WAVE below to "A", "B" or "all".
"""
import glob, os, shutil, subprocess, sys, time, zipfile

WAVE = os.environ.get("AGRI_WAVE", "all")
WORK = "/kaggle/working/locust"
RESULTS = "/kaggle/working/agriwatch_results.zip"


def unpack():
    if os.path.exists(os.path.join(WORK, "run_jobs.py")):
        return
    zips = glob.glob("/kaggle/input/**/agriwatch_locust_bundle.zip", recursive=True)
    if zips:
        with zipfile.ZipFile(zips[0]) as z:
            z.extractall(WORK)
    else:                                      # Kaggle usually unpacks uploaded zips into a folder
        hits = glob.glob("/kaggle/input/**/run_jobs.py", recursive=True)
        if not hits:
            sys.exit("bundle not found: attach the dataset built by kaggle/make_bundle.py")
        shutil.copytree(os.path.dirname(hits[0]), WORK, dirs_exist_ok=True)
    for prev in glob.glob("/kaggle/input/**/agriwatch_results*.zip", recursive=True):
        with zipfile.ZipFile(prev) as z:       # results and checkpoints of an earlier session
            z.extractall(WORK)
        print("restored", prev, flush=True)


def pack():
    with zipfile.ZipFile(RESULTS, "w", zipfile.ZIP_DEFLATED) as z:
        for pat in ("output/rolling_nn_*", "output/ckpt_*.pkl", "output/tune/*", "logs/*.log", "kaggle_env.txt"):
            for f in glob.glob(os.path.join(WORK, pat)):
                z.write(f, os.path.relpath(f, WORK))


def main():
    unpack()
    os.chdir(WORK)
    env = subprocess.run([sys.executable, "-c", "import torch,sys;print(sys.version.split()[0], torch.__version__, "
                          "[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())])"],
                         capture_output=True, text=True).stdout
    open("kaggle_env.txt", "w").write(env)
    print("environment:", env, flush=True)
    # fail fast if the attached bundle is older than this wave (Kaggle can mount the previous dataset version)
    subprocess.run([sys.executable, "run_jobs.py", "--wave", WAVE, "--list"], check=True)
    subprocess.run([sys.executable, "run_jobs.py", "--smoke"], check=True)
    p = subprocess.Popen([sys.executable, "run_jobs.py", "--wave", WAVE, "--per-gpu", "2"])
    while p.poll() is None:                    # keep a fresh results zip in case the session is cut short
        time.sleep(600); pack()
    pack()
    if p.returncode:
        sys.exit(f"run_jobs.py --wave {WAVE} exited with code {p.returncode}")
    subprocess.run([sys.executable, "run_jobs.py", "--wave", WAVE, "--list"])
    print("download", RESULTS, "and unzip it into the locust folder", flush=True)


main()
