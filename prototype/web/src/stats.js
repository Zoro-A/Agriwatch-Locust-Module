import { mean, sd } from './util.js'

export const PERSISTENCE = 'P persistence (sightings only)'
export const CONVLSTM_SEEDS = 'M ConvLSTM [sight_month]'

/** One row of rolling_all_models.csv. */
export const modelRow = (results, target, model, h) =>
  results.models.find((r) => r.target === target && r.model === model && r.horizon === h)

/** Seed runs (rolling_nn_*_s{seed}.csv) of one model: individual values, mean and sd. */
export function seedStats(results, target, model, h) {
  const rows = results.seeds.filter((r) => r.target === target && r.model === model && r.horizon === h)
  const vals = rows.map((r) => r.pr_auc)
  return { rows, vals, n: vals.length, mean: vals.length ? mean(vals) : null, sd: sd(vals), seeds: rows.map((r) => r.seed) }
}

export const prevalence = (results, target, h) => modelRow(results, target, 'B0 prior', h)?.prevalence

/** Labels shown in the UI, keyed by the model name used in the CSVs. */
export const MODEL_INFO = {
  'B0 prior': { name: 'Climatological prior', code: 'B0', group: 'env' },
  'B1 logistic': { name: 'Logistic regression', code: 'B1', group: 'env' },
  'B2 random forest': { name: 'Random forest', code: 'B2', group: 'env' },
  'B2b LightGBM+neighbours': { name: 'LightGBM + neighbour cells', code: 'B2b', group: 'env' },
  [PERSISTENCE]: { name: 'Persistence rule', code: 'P', group: 'sight' },
  'S2 random forest + sightings': { name: 'Random forest + sightings', code: 'S2', group: 'sight' },
  'S2b LightGBM + sightings': { name: 'LightGBM + sightings', code: 'S2b', group: 'sight' },
  'M ConvLSTM': { name: 'ConvLSTM', code: 'M', group: 'nn-env' },
  'B3 per-cell LSTM': { name: 'Per-cell LSTM', code: 'B3', group: 'nn-env' },
  'M ConvLSTM [sight_month]': { name: 'ConvLSTM', code: 'M', group: 'nn-sight' },
  'B3 per-cell LSTM [sight_month]': { name: 'Per-cell LSTM', code: 'B3', group: 'nn-sight' },
  'G ConvGRU [sight_month]': { name: 'ConvGRU', code: 'G', group: 'nn-sight' },
  'U small U-Net [sight_month]': { name: 'Small U-Net', code: 'U', group: 'nn-sight' },
  'R persistence-residual ConvLSTM [sight_month_pers]': { name: 'Persistence-residual ConvLSTM', code: 'R', group: 'nn-sight' },
  'M ConvLSTM [sight_month] {w2-long-lo-focal}': { name: 'ConvLSTM', code: 'M*', group: 'nn-tuned' },
  'G ConvGRU [sight_month] {w2-short-lo-focal}': { name: 'ConvGRU', code: 'G*', group: 'nn-tuned' },
  'R persistence-residual ConvLSTM [sight_month_pers] {w2-short-lo-bce}': { name: 'Persistence-residual ConvLSTM', code: 'R*', group: 'nn-tuned' },
}

/** CSV model name of a model code (e.g. 'R*'). */
export const modelOfCode = (code) => Object.keys(MODEL_INFO).find((k) => MODEL_INFO[k].code === code && MODEL_INFO[k].group !== 'nn-env')

/** Row of the pre-registered decision table (output/decision_any.csv) for a model code and horizon. */
export const decisionRow = (results, code, h) => (results.decision ?? []).find((r) => r.code === code && r.h === h)
export const passes = (r) => r != null && (r.beats === true || r.beats === 'True')
export const fmtP = (p) => (p == null ? '–' : p === 0 ? '<0.001' : p.toFixed(3))

export const GROUPS = {
  env: { title: 'Environment only, no neural network', note: 'satellite and climate anomalies' },
  sight: { title: 'Using recent sightings', note: 'what was recorded in the last months' },
  'nn-env': { title: 'Neural networks, environment only', note: 'single run' },
  'nn-sight': { title: 'Neural networks, sightings + month', note: 'seeds shown as dots' },
  'nn-tuned': { title: 'Tuned on 2015–2016, then tested once', note: '5 seeds shown as dots' },
}
