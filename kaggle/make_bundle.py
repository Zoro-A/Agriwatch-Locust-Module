"""Build the Kaggle upload: a dataset holding the code + model-ready arrays, and a script kernel that runs the jobs.

python kaggle/make_bundle.py [--user KAGGLE_USERNAME]

Writes kaggle/dist/dataset/agriwatch_locust_bundle.zip (+ dataset-metadata.json) and kaggle/dist/kernel/
(kaggle_entry.py + kernel-metadata.json). Upload by hand (kaggle/README.md) or with the kaggle CLI:
  kaggle datasets create -p kaggle/dist/dataset          (first time; later: kaggle datasets version -p ... -m "msg")
  kaggle kernels push -p kaggle/dist/kernel
The raw FAO / satellite CSVs are not included: the arrays in output/ are all the runs need.
"""
import argparse, glob, json, os, shutil, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARRAYS = ["output/features.npz", "output/labels.npz", "output/sightings.npz"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="YOUR_KAGGLE_USERNAME")
    ap.add_argument("--wave", default="all", help="wave the kernel runs: A, B, all, C1, C2, D1 or D2")
    a = ap.parse_args()
    dist = os.path.join(HERE, "dist")
    shutil.rmtree(dist, ignore_errors=True)
    ds, kn = os.path.join(dist, "dataset"), os.path.join(dist, "kernel")
    os.makedirs(ds); os.makedirs(kn)
    files = sorted(glob.glob(os.path.join(ROOT, "*.py"))) + sorted(glob.glob(os.path.join(ROOT, "tests", "*.py")))
    files += [os.path.join(ROOT, f) for f in ARRAYS] + [os.path.join(ROOT, "docs", "PREREGISTRATION.md")]
    if os.path.exists(os.path.join(ROOT, "output", "tune", "frozen.json")):       # Waves C2 / D2 need the frozen choices
        files.append(os.path.join(ROOT, "output", "tune", "frozen.json"))
    zp = os.path.join(ds, "agriwatch_locust_bundle.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.relpath(f, ROOT))
    json.dump({"title": "agriwatch-locust-bundle", "id": f"{a.user}/agriwatch-locust-bundle",
               "licenses": [{"name": "other"}]}, open(os.path.join(ds, "dataset-metadata.json"), "w"), indent=2)
    entry = open(os.path.join(HERE, "kaggle_entry.py"), encoding="utf-8").read()
    old = 'WAVE = os.environ.get("AGRI_WAVE", "all")'
    assert old in entry
    open(os.path.join(kn, "kaggle_entry.py"), "w", encoding="utf-8").write(
        entry.replace(old, f'WAVE = os.environ.get("AGRI_WAVE", "{a.wave}")'))
    json.dump({"id": f"{a.user}/agriwatch-locust-runs", "title": "agriwatch-locust-runs",
               "code_file": "kaggle_entry.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "enable_internet": False, "machine_shape": "NvidiaTeslaT4",
               "dataset_sources": [f"{a.user}/agriwatch-locust-bundle"]},
              open(os.path.join(kn, "kernel-metadata.json"), "w"), indent=2)
    print(f"{len(files)} files, {os.path.getsize(zp) / 1e6:.1f} MB -> {zp}")
    print("kernel ->", kn)


if __name__ == "__main__":
    main()
