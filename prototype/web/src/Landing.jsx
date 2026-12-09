import React, { useEffect, useMemo, useRef, useState } from 'react'
import { fetchForecast, fetchMeta, fetchResults } from './api.js'
import { Mark, Tick } from './components/Icons.jsx'
import GridMap from './components/GridMap.jsx'
import RiskLegend from './components/RiskLegend.jsx'
import { useMapTheme } from './mapTheme.js'
import { captured, topFlags } from './hooks.js'
import { fmt, niceDate, niceRange } from './util.js'

// One replay date used to illustrate the maps. It is a typical date, not the best one: R* scores 0.528
// against persistence 0.492 on it, and on several other dates persistence scores higher.
const DEMO_ORIGIN = '2020-05-08'
const APP = '/app#/forecast'

const OUT_LABEL = [['unknown, never surveyed', 0], ['survey found none', 1], ['locust recorded', 2]]

export default function Landing() {
  const [meta, setMeta] = useState(null)
  const [results, setResults] = useState(null)
  const [fc, setFc] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    Promise.all([fetchMeta(), fetchResults(), fetchForecast(DEMO_ORIGIN, 'replay')])
      .then(([m, r, f]) => {
        setMeta(m); setResults(r); setFc(f)
        // a link such as "/#results" lands before the maps exist; scroll again once they have laid out
        const id = window.location.hash.slice(1)
        if (id) setTimeout(() => document.getElementById(id)?.scrollIntoView(), 120)
      })
      .catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== 'Enter' || e.target.closest('a, button, input, select, textarea')) return
      window.location.href = APP
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const dec = results?.decision ?? []
  const row = (code, h) => dec.find((r) => r.code === code && +r.h === h)
  const rs28 = row('R*', 28), p28 = row('P', 28)

  return (
    <div className="lp">
      <header className="side lp-band">
        <a className="brand" href="/" aria-label="AgriWatch, home">
          <Mark size={34} />
          <div>
            <div className="brand-name">AgriWatch</div>
            <div className="brand-sub">Locust module · F26-061</div>
          </div>
        </a>
        <nav className="lp-nav" aria-label="Sections">
          <a href="#story">How it forecasts</a>
          <a href="#test">How it was tested</a>
          <a href="#results">Results</a>
          <a href="#limits">Limits</a>
        </nav>
        <a className="lp-band-cta" href={APP}>Open the forecast <span aria-hidden="true">→</span></a>
      </header>

      <main>
        <section className="lp-hero">
          <div className="lp-hero-copy">
            <p className="lp-kicker">FAST NUCES Lahore · Final-year project F26-061 · Locust module</p>
            <h1>Where desert locusts are likely to be, 28 to 56&nbsp;days ahead.</h1>
            <p className="lp-lede">
              AgriWatch forecasts desert-locust presence risk over Cholistan, Tharparkar and the Rajasthan margin, cell by cell,
              on a grid of 672 squares a quarter of a degree wide. Its model, <b className="rs">R*</b>, starts from where locusts were
              last seen and learns how that picture changes, from six months of satellite, climate and survey maps.
            </p>
            <p className="readout lp-result">
              {rs28 && p28 ? <>Tested once on the 2019–2020 outbreak, R* scored <b className="rs">{fmt(rs28.ens)}</b> PR-AUC at 28 days
                against <b>{fmt(p28.mean)}</b> for the persistence rule it had to beat, and won at all three horizons under a rule
                fixed before the test.</> : <span className="skeleton" style={{ display: 'block', height: 64 }} />}
            </p>
            <div className="lp-actions">
              <a className="btn lp-btn" href={APP}>Open the forecast <span aria-hidden="true">→</span></a>
              <a className="btn ghost lp-btn" href="#test">See how it was tested</a>
              <span className="lp-key"><kbd>Enter</kbd> opens the forecast</span>
            </div>
            <dl className="meta-strip lp-meta">
              <div><dt>Region</dt><dd>24–31°N · 68–74°E</dd></div>
              <div><dt>Grid</dt><dd>28 × 24 cells · 0.25°</dd></div>
              <div><dt>Horizons</dt><dd>28 · 42 · 56 days</dd></div>
              <div><dt>Test</dt><dd>45 origins · 2019–20</dd></div>
              <div><dt>Model</dt><dd className="rs">R* · 5 seeds</dd></div>
            </dl>
          </div>
          <HeroPlate meta={meta} fc={fc} error={error} />
        </section>

        {error && (
          <section className="lp-section">
            <div className="callout"><p><b>Can't reach the model server.</b> Start it from the project folder with <span className="code">python prototype/app.py</span>, then reload. ({error})</p></div>
          </section>
        )}

        <Story meta={meta} fc={fc} rows={{ r28: rs28, p28, r56: row('R*', 56), p56: row('P', 56) }} />
        <Test />
        <Results dec={dec} />
        <Limits />

        <section className="lp-close">
          <div>
            <h2>See it run on any date from 2007 to 2020.</h2>
            <p>Six tools: forecast maps with an alert planner, the inputs the network reads, a what-if lab, the backtest, the model comparison and the labels.</p>
          </div>
          <a className="btn lp-btn lp-btn-invert" href={APP}>Open the forecast <span aria-hidden="true">→</span></a>
        </section>
      </main>

      <footer className="colophon">
        <span>Locust module: <b>Mahhee Ibn Ahmar Bukhari</b> · Supervisor: <b>Ms. Umm e Amarrah</b></span>
        <span>Sources: FAO Desert Locust records · MODIS MOD13Q1 · ERA5-Land</span>
        <span className="tag">Research prototype · not an operational warning</span>
      </footer>
    </div>
  )
}

/* ------------------------------------------------------------------ hero plate: one real R* scene */
function HeroPlate({ meta, fc, error }) {
  const risk = fc?.model?.[0], out = fc?.outcome?.[0], st = fc?.stats?.[0]
  const flags = useMemo(() => (risk ? topFlags(risk, 0.1) : null), [risk])
  const capR = flags && out ? captured(flags, out) : null
  const flagsP = useMemo(() => (fc ? topFlags(fc.persistence, 0.1) : null), [fc])
  const capP = flagsP && out ? captured(flagsP, out) : null
  return (
    <figure className="lp-hero-plate">
      <div className="mapcard is-model">
        <header><span className="plate-id">a</span><h3>R* risk, 28 days ahead</h3></header>
        <p className="mc-sub">Forecast made {niceDate(DEMO_ORIGIN)} for {st?.window ? niceRange(st.window[0], st.window[1]) : '…'}. Outlined: the 10% of cells it would put on alert.</p>
        <div className="mapcanvas">
          {meta && risk ? <><GridMap grid={meta.grid} values={risk} flags={flags} /><div className="scan" /></>
            : <div className={error ? 'lp-plate-empty' : 'skeleton'} style={{ aspectRatio: '24 / 29' }} />}
        </div>
        <div className="plate-foot"><span>Replay · out-of-sample</span><span>Grid <b>28 × 24</b></span></div>
      </div>
      <RiskLegend />
      {capR && capP && (
        <figcaption className="lp-cap">
          On this date surveys recorded locusts in <b>{capR.pos}</b> cells. R*'s alert area covered <b className="rs">{capR.hit}</b> of them,
          persistence's <b>{capP.hit}</b>. One date, picked as typical rather than best; the scores above pool all 45 forecast dates.
        </figcaption>
      )}
    </figure>
  )
}

/* ------------------------------------------------------------------ story: a pinned plate, steps scroll past */
function Story({ meta, fc, rows }) {
  const T = useMapTheme()
  const [step, setStep] = useState(0)
  const refs = useRef([])
  const out = fc?.outcome?.[0]
  const known = out ? out.flat().filter((v) => v !== 0).length : null
  const pos = out ? out.flat().filter((v) => v === 2).length : null
  const d28 = rows.r28 && rows.p28 ? rows.r28.ens - rows.p28.mean : null
  const d56 = rows.r56 && rows.p56 ? rows.r56.ens - rows.p56.mean : null

  const steps = [
    {
      title: 'What surveys recorded', plate: 'Recorded outcome', kind: 'outcome', values: out,
      body: <>Every cell in the target window is one of three things: an FAO record of locusts, a survey that found none, or
        unknown because nobody looked. Unknown is never counted as “no locusts”: it is left out of training and scoring.
        {known != null && <> In this window <b>{known}</b> of 672 cells are known and <b>{pos}</b> had locusts.</>}</>,
      legend: <div className="legend lp-legend">{OUT_LABEL.map(([l, k]) => <span key={k}><i className={`sw${k === 0 ? ' hatch' : ''}`} style={{ background: T.outcome[k] }} />{l}</span>)}</div>,
    },
    {
      title: 'The rule to beat', plate: 'Persistence rule', kind: 'risk', values: fc?.persistence,
      body: <>Persistence says locusts will be where they were recently seen: a decaying record of each cell's sightings plus a share
        from its neighbours. It needs no training and is hard to beat, so every model in this project is scored against it.
        The plain ConvLSTM from the mid-term <b>did not</b> beat it.</>,
    },
    {
      title: 'R*, 28 days ahead', plate: 'R* risk, 28 days', kind: 'risk', values: fc?.model?.[0], model: true,
      body: <>R* takes the persistence map and adds a correction learned by a ConvLSTM, a network that reads a sequence of maps and
        learns space and time together. Its input is twelve 16-day steps of vegetation, surface water, temperature, rain, soil
        moisture and sighting maps. Five copies trained from different random seeds are averaged.
        {d28 != null && <> Over the whole test it led persistence by <b className="rs">+{fmt(d28)}</b> PR-AUC at 28 days.</>}</>,
    },
    {
      title: 'Further ahead: 56 days', plate: 'R* risk, 56 days', kind: 'risk', values: fc?.model?.[2], model: true,
      body: <>Further ahead the risk spreads and softens, because recent sightings say less about two months from now.
        This is where the learned correction helps most:{d56 != null && <> the lead grew to <b className="rs">+{fmt(d56)}</b> at 56 days</>}.
        Both the 42- and 56-day forecasts passed the pre-registered rule as well.</>,
    },
  ]

  useEffect(() => {
    const io = new IntersectionObserver((es) => {
      es.forEach((e) => { if (e.isIntersecting) setStep(+e.target.dataset.i) })
    }, { rootMargin: '-45% 0px -45% 0px' })
    refs.current.forEach((el) => el && io.observe(el))
    return () => io.disconnect()
  }, [])

  const s = steps[step]
  const plate = (st, i, mobile) => (
    <div className={`mapcard${st.model ? ' is-model' : ''}`}>
      <header><span className="plate-id">{'abcd'[i]}</span><h3>{st.plate}</h3></header>
      <p className="mc-sub">{niceDate(DEMO_ORIGIN)} · replay</p>
      <div className="mapcanvas">
        {meta && st.values ? <>
          <GridMap grid={meta.grid} values={st.values} kind={st.kind} />
          {!mobile && <div className="scan" key={i} />}
        </> : <div className="skeleton" style={{ aspectRatio: '24 / 29' }} />}
      </div>
      <div className="lp-plate-legend">{st.legend ?? <RiskLegend />}</div>
    </div>
  )

  return (
    <section className="lp-section lp-story" id="story">
      <h2 className="lp-h2">How it forecasts, in four plates</h2>
      <div className="lp-story-grid">
        <div className="lp-steps">
          {steps.map((st, i) => (
            <article key={st.title} className={`lp-step${i === step ? ' on' : ''}`} data-i={i} ref={(el) => { refs.current[i] = el }}>
              <span className="lp-step-id">{'abcd'[i]}</span>
              <h3>{st.title}</h3>
              <p>{st.body}</p>
              <div className="lp-step-map">{plate(st, i, true)}</div>
            </article>
          ))}
        </div>
        <div className="lp-pin" aria-live="polite">{plate(s, step, false)}</div>
      </div>
    </section>
  )
}

/* ------------------------------------------------------------------ the test, as a ledger */
function Test() {
  const ledger = [
    ['Mid-term', 'Plain ConvLSTM, 3 seeds', 'Scored 0.445 against persistence 0.526 at 28 days. It did not beat the rule, and the report says so.'],
    ['3 Nov 2026', 'Pre-registered', 'Wrote down the new models and the decision rule before running them: seed ensemble, paired block bootstrap, Holm correction.'],
    ['4 Nov 2026', 'Tuned on 2015–2016 only', '192 development runs chose one setting per model. The choices were committed to git (2f4c0a8) before any test run.'],
    ['5 Nov 2026', 'Tested once on 2019–2020', 'Each frozen model ran once, with 5 seeds, over 45 forecast dates. 21 comparisons, one correction for all of them.'],
  ]
  return (
    <section className="lp-section lp-test" id="test">
      <div className="lp-split">
        <div>
          <h2 className="lp-h2">Decided before the test, not after it.</h2>
          <p className="prose">A forecast that looks good can be tuned to look good. Here, how a model would be judged was fixed before
            it saw the test years, and the test was run once.</p>
        </div>
        <ol className="lp-ledger">
          {ledger.map(([d, t, b]) => (
            <li key={d}><span className="lp-ledger-d">{d}</span><div><h3>{t}</h3><p>{b}</p></div></li>
          ))}
        </ol>
      </div>
      <dl className="lp-rules">
        <div><dt>Rolling origin</dt><dd>Forecasts are made in time order. The model is refitted every six dates on labels whose windows had already ended, so it never sees the future.</dd></div>
        <div><dt>Known cells only</dt><dd>Scores use only cells a survey actually covered. About 12% of cell-windows have a known label.</dd></div>
        <div><dt>Read against chance</dt><dd>PR-AUC by guessing equals the share of known cells with locusts, about 0.37 here, so 0.37 is the floor, not 0.</dd></div>
      </dl>
    </section>
  )
}

/* ------------------------------------------------------------------ results: every model on one yardstick */
const NAMES = {
  'R*': 'R* · residual ConvLSTM, tuned', R: 'R · residual ConvLSTM, untuned', 'G*': 'G* · ConvGRU, tuned', G: 'G · ConvGRU',
  'M*': 'M* · ConvLSTM, tuned', M: 'M · ConvLSTM', U: 'U · small U-Net', B3: 'B3 · per-cell LSTM', P: 'Persistence rule',
}
function Results({ dec }) {
  const [h, setH] = useState(28)
  const rows = dec.filter((r) => +r.h === h && NAMES[r.code]).map((r) => ({ ...r, v: r.code === 'P' ? r.mean : r.ens }))
    .sort((a, b) => b.v - a.v)
  const prev = rows[0]?.prev
  const lo = 0.3, hi = 0.65, f = (v) => Math.max(0, Math.min(1, (v - lo) / (hi - lo))), x = (v) => `${f(v) * 100}%`
  return (
    <section className="lp-section lp-results" id="results">
      <div className="lp-results-head">
        <div>
          <h2 className="lp-h2">Every model, on the same yardstick.</h2>
          <p className="prose">Pooled PR-AUC over the 2019–2020 rolling-origin test, ensembles of seeds. Only R* beat persistence under the
            pre-registered rule; the untuned R came close but not close enough.</p>
        </div>
        <div className="seg" role="group" aria-label="Horizon">
          {[28, 42, 56].map((v) => <button key={v} aria-pressed={h === v} onClick={() => setH(v)}>{v} days</button>)}
        </div>
      </div>
      <div className="lp-bars" role="table" aria-label={`PR-AUC at ${h} days`}>
        <div className="lp-bar-row lp-bar-head" role="row">
          <span role="columnheader">Model</span><span role="columnheader">PR-AUC</span><span role="columnheader">Holm p</span><span role="columnheader">Beats rule</span>
        </div>
        {rows.map((r) => (
          <div key={r.code} role="row" className={`lp-bar-row${r.code === 'R*' ? ' is-rs' : ''}${r.code === 'P' ? ' is-p' : ''}`}>
            <span role="cell" className="lp-bar-name">{NAMES[r.code]}</span>
            <span role="cell" className="lp-bar-track">
              <i style={{ transform: `scaleX(${f(r.v)})` }} />
              {prev != null && <em className="lp-chance" style={{ left: x(prev) }} aria-hidden="true" />}
              <b>{fmt(r.v)}</b>
            </span>
            <span role="cell" className="mono lp-bar-p">{r.p_holm == null ? '–' : r.p_holm < 0.001 ? '< 0.001' : fmt(r.p_holm)}</span>
            <span role="cell" className="lp-bar-ok">{r.code === 'P' ? 'the rule' : r.code === 'B3' ? '–' : r.beats === 'True' || r.beats === true ? <><Tick /> yes</> : 'no'}</span>
          </div>
        ))}
      </div>
      <p className="chart-note">Bars start at 0.30. The dashed tick is chance ({fmt(prev, 2)}). B3 was a descriptive baseline outside the rule. Source: <span className="code">output/decision_any.csv</span>.</p>
    </section>
  )
}

/* ------------------------------------------------------------------ limits, said plainly */
function Limits() {
  const items = [
    ['One outbreak period.', 'The test covers 2019–2020, a single large outbreak. Quiet years were not tested.'],
    ['Any stage only.', 'Hopper and band (breeding) records are too rare to test: about 63 cell-steps in 2008–2018, nearly all in 2010.'],
    ['A correction, not a new idea.', 'R* improves on persistence; it does not replace it, and no claim of a novel architecture is made.'],
    ['Not a warning service.', 'A research prototype with no field trial. Live maps before 15 Oct 2020 were seen in training; replay is the honest history.'],
  ]
  return (
    <section className="lp-section lp-limits" id="limits">
      <h2 className="lp-h2">What this does not show.</h2>
      <ul>{items.map(([t, b]) => <li key={t}><b>{t}</b> {b}</li>)}</ul>
    </section>
  )
}
