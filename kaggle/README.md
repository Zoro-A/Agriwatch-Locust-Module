# Running the pre-registered jobs on Kaggle (GPU T4 x2)

25 rolling-origin runs (docs/PREREGISTRATION.md): Wave A finishes the mid-term design (7 runs), Wave B trains the three
new models G ConvGRU, U small U-Net and R persistence-residual ConvLSTM, 3 seeds x 2 targets (18 runs). One run is about
25-40 min on a laptop CPU; on Kaggle each GPU takes 2 runs at a time, so T4 x2 runs 4 in parallel.

## 1. Build the upload (on this computer)
```
cd locust
.venv\Scripts\python.exe kaggle\make_bundle.py --user YOUR_KAGGLE_USERNAME
```
This writes `kaggle/dist/dataset/agriwatch_locust_bundle.zip` (code + arrays, ~6 MB) and `kaggle/dist/kernel/`.

## 2a. Upload through the website (no setup)
1. kaggle.com -> Create -> New Dataset -> upload `agriwatch_locust_bundle.zip`, name it `agriwatch-locust-bundle`, keep it private.
2. Create -> New Notebook. Right panel: Add Input -> your dataset. Settings: Accelerator **GPU T4 x2**, Persistence: files.
3. Paste the whole of `kaggle/kaggle_entry.py` into one cell.
4. Save Version -> **Save & Run All (Commit)**. This runs in the background (you can close the browser), up to 12 h.
5. When it finishes: open the version -> Output -> download `agriwatch_results.zip`.

## 2b. Or with the Kaggle CLI (lets Claude drive it)
1. `.venv\Scripts\python.exe -m pip install kaggle`
2. kaggle.com -> Settings -> API -> Create New Token, and save the downloaded `kaggle.json` as
   `C:\Users\<you>\.kaggle\kaggle.json`. Never paste the token into a chat or commit it.
3. ```
   kaggle datasets create -p kaggle\dist\dataset
   kaggle kernels push -p kaggle\dist\kernel
   kaggle kernels status YOUR_KAGGLE_USERNAME/agriwatch-locust-runs
   kaggle kernels output YOUR_KAGGLE_USERNAME/agriwatch-locust-runs -p kaggle\results
   ```
   If `kernels push` rejects `machine_shape`, delete that line from `kernel-metadata.json` and choose GPU T4 x2 in the
   notebook settings on the website instead.

## 3. Bring the results back
Unzip `agriwatch_results.zip` into the `locust` folder (it holds `output/rolling_nn_*`, checkpoints and `logs/`), then:
```
.venv\Scripts\python.exe run_jobs.py --list        # every job should say "done"
.venv\Scripts\python.exe compare_models.py         # applies the pre-registered rule -> docs/RESULTS_FINAL.md
```

## Wave C (tuning, docs/PREREGISTRATION.md section C)
1. `make_bundle.py --user ... --wave C1`, upload a new dataset version, push the kernel: 192 short runs on the
   2015-2016 development period, written to `output/tune/`.
2. Bring the results back, then `python select_configs.py` (refuses until all 192 exist) -> `output/tune/frozen.json`
   and `docs/WAVE_C_SELECTION.md`. **Commit both before step 3.**
3. `make_bundle.py --user ... --wave C2` (the bundle now carries frozen.json), new dataset version, push: the chosen
   configuration of each model, seeds 0-4, on the 2019-2020 test. Then `python compare_models.py`.

Dataset updates: `kaggle datasets version -p . -m "message"` run from inside `kaggle/dist/dataset` (the Windows CLI
mishandles relative paths with slashes); push the kernel from inside `kaggle/dist/kernel` with `-p .`.

## Wave D (docs/PREREGISTRATION.md, Wave D)
1. `make_bundle.py --user ... --wave D1`, new dataset version, push: 128 development runs of P (PredRNN-v2) and S (SimVP)
   residual models on 2015-2016, written to `output/tune/`.
2. Bring the results back, then `python select_configs.py --wave D` (refuses until all 128 exist; adds P and S to
   `frozen.json` without touching the Wave C entries) -> `docs/WAVE_D_SELECTION.md`. **Commit both before step 3.**
3. `make_bundle.py --user ... --wave D2`, new dataset version, push: P* and S*, seeds 0-4, on the 2019-2020 test.
The ablation L (LightGBM residual) needs no GPU: `python run_rolling_gbm.py` on this computer.

## If the session stops early
Make a new version of the notebook with the previous `agriwatch_results.zip` added as an extra input. Finished runs are
skipped and interrupted runs resume from their checkpoints. `AGRI_WAVE=A` or `B` (environment variable) limits the waves.

## What the first minutes print
`kaggle_env.txt` (Python, torch, GPU names) and a smoke test: 2 epochs of each model kind with seconds per epoch. If the
smoke test fails, nothing else runs, so a broken environment costs minutes, not hours.
