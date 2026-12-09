import React, { useMemo, useState } from 'react'
import GridMap, { cellLat, cellLon } from '../components/GridMap.jsx'
import OriginBar from '../components/OriginBar.jsx'
import { Sparkline, ChannelStrip } from '../components/Series.jsx'
import { useMapTheme } from '../mapTheme.js'
import RiskLegend from '../components/RiskLegend.jsx'
import { captured, rankCells, topFlags, useForecast, useInputs } from '../hooks.js'
import { fmt, niceRange } from '../util.js'

const OUT_NAME = ['unknown', 'survey: none', 'locust recorded']

export default function Forecast({ meta, results, sel, setSel }) {
  const g = meta.grid
  const M = meta.model.code
  const T = useMapTheme()
  const { data, loading, err } = useForecast(sel.origin, sel.mode)
  const inputs = useInputs(sel.origin)
  const [q, setQ] = useState(10)          // alert area, % of all cells
  const [grey, setGrey] = useState(false)
  const hz = sel.hz, cell = sel.cell
  const st = data?.stats?.[hz]
  const out = data?.outcome?.[hz] ?? null
  const risk = data?.model?.[hz]
  const pers = data?.persistence

  const flagsC = useMemo(() => (risk ? topFlags(risk, q / 100) : null), [risk, q])
  const flagsP = useMemo(() => (pers ? topFlags(pers, q / 100) : null), [pers, q])
  const capC = out && flagsC ? captured(flagsC, out) : null
  const capP = out && flagsP ? captured(flagsP, out) : null
  const top = useMemo(() => (risk ? rankCells(risk).slice(0, 8) : []), [risk])

  const select = (r, c) => setSel({ cell: { r, c } })
  const describe = (r, c) => (
    <>
      <div className="mono" style={{ color: 'var(--gold)' }}>{cellLat(g, r).toFixed(3)}°N {cellLon(g, c).toFixed(3)}°E</div>
      <div>{M} risk <b>{fmt(risk[r][c], 2)}</b></div>
      <div>Persistence <b>{fmt(pers[r][c], 2)}</b></div>
      {out && <div>Outcome <b>{OUT_NAME[out[r][c]]}</b></div>}
    </>
  )
  const winLabel = st?.window ? niceRange(st.window[0], st.window[1]) : null
  const diff = st && st.pr_model != null ? st.pr_model - st.pr_persistence : null
  const chance = st && st.known ? st.pos / st.known : null
  const decM = (results?.decision ?? []).find((r) => r.code === M && +r.h === meta.horizons[hz])
  const decP = (results?.decision ?? []).find((r) => r.code === 'P' && +r.h === meta.horizons[hz])
  const scanKey = `${sel.origin}-${sel.mode}-${hz}`
  const flagged = Math.round((q / 100) * g.rows * g.cols)

  return (
    <div className="screen">
      <header className="scene-head">
        <div>
          <h1>Desert locust risk, {meta.horizons[hz]} days ahead</h1>
          <p>Pick a forecast date. {M} reads the previous six months of satellite, climate and sighting maps and returns a risk map for each horizon, read here against the persistence rule and what surveys later found.</p>
        </div>
        {decM && decP && (
          <div className="study" aria-label="Rolling-origin test result">
            <div className="k">2019–2020 test · {meta.horizons[hz]} d · pooled PR-AUC</div>
            <div className="nums"><b>{fmt(decM.ens)}</b> <small>{M}</small> &nbsp;vs&nbsp; <em>{fmt(decP.mean)}</em> <small>persistence</small></div>
          </div>
        )}
      </header>
      <dl className="meta-strip">
        <div><dt>Forecast made</dt><dd>{sel.origin}</dd></div>
        <div><dt>Horizon</dt><dd>{meta.horizons[hz]} days</dd></div>
        <div><dt>Target window</dt><dd>{winLabel ?? '–'}</dd></div>
        <div><dt>Mode</dt><dd>{data?.mode === 'live' ? (data?.in_training ? 'Live · seen in training' : 'Live · after cut-off') : 'Replay · out of sample'}</dd></div>
        <div><dt>Model</dt><dd className="rs">{M} · {meta.model.seeds.length}-seed ensemble</dd></div>
        <div><dt>Grid</dt><dd>{g.rows} × {g.cols} @ {g.cell}°</dd></div>
      </dl>
      <OriginBar meta={meta} sel={sel} setSel={setSel} info={data} />

      {err ? <div className="callout" style={{ marginTop: 20 }}><p><b>Could not load this forecast.</b> {err}</p></div> : (
        <>
          <p className="readout" aria-live="polite">
            {st?.known && diff != null ? <>
              For {winLabel}, {M} scores <b className="rs">{fmt(st.pr_model, 2)}</b> PR-AUC and persistence <b>{fmt(st.pr_persistence, 2)}</b>; a random map would score <b>{fmt(chance, 2)}</b> ({st.pos} of {st.known} known cells had locust). {diff >= 0 ? `${M} is ahead on this date` : 'Persistence is ahead on this date'}.
              {data?.mode === 'live' && data?.in_training && <span className="flag">not a fair test: date was in training</span>}
            </> : st?.known ? <>For {winLabel}, surveys recorded {st.pos} locust cells among {st.known} known cells, so PR-AUC cannot be scored for this date alone.</>
              : <>No survey outcome is recorded for this window yet: the maps are a prediction, not a result.</>}
          </p>

          <div className="maps">
            <MapCard id="a" model scanKey={scanKey} title={`${M} forecast`} sub={`Risk of locust presence, ${meta.horizons[hz]} days ahead. Click a cell to inspect it.`} loading={loading}
              foot={<><span>outlined: top <b>{q}%</b> ({flagged} cells)</span><span>{meta.model.seeds.length} seeds averaged</span></>}>
              {data ? <GridMap grid={g} values={risk} mask={grey ? out : null} flags={flagsC} selected={cell} onSelect={select} describe={describe} /> : <Skel />}
            </MapCard>
            <MapCard id="b" scanKey={scanKey} title="Persistence rule" sub="Recent sightings only, no learning. The same map at every horizon." loading={loading}
              foot={<><span>outlined: top <b>{q}%</b></span><span>the rule to beat</span></>}>
              {data ? <GridMap grid={g} values={pers} mask={grey ? out : null} flags={flagsP} selected={cell} onSelect={select} describe={describe} /> : <Skel />}
            </MapCard>
            <MapCard id="c" scanKey={scanKey} title="Recorded outcome" sub={winLabel ? `What surveys found, ${winLabel}.` : 'Not yet recorded.'} loading={loading}
              foot={st?.known ? <><span><b>{st.known}</b> known cells</span><span><b>{st.pos}</b> with locust</span></> : <span>no survey records</span>}>
              {data && out ? <GridMap grid={g} values={out} kind="outcome" selected={cell} onSelect={select} describe={describe} /> : (
                <div className="empty-map">
                  {data ? <div><div className="t">Nothing to compare yet</div><p>This window has not happened, or has no records. It is a prediction, not a result.</p></div> : <Skel />}
                </div>
              )}
            </MapCard>
          </div>

          <RiskLegend />
          <div className="legend" style={{ marginTop: 10, gap: 26 }}>
            <span><i className="sw" style={{ background: T.outcome[2] }} /> locust recorded</span>
            <span><i className="sw" style={{ background: T.outcome[1] }} /> survey found none</span>
            <span><i className="sw" style={{ background: T.outcome[0], backgroundImage: 'repeating-linear-gradient(135deg, transparent 0 4px, rgba(110,125,145,.4) 4px 5px)' }} /> unknown, not scored</span>
            <label className="check-inline"><input type="checkbox" checked={grey} onChange={(e) => setGrey(e.target.checked)} disabled={!out} /> grey out unknown cells on the risk maps</label>
          </div>

          <div className="panels">
            <section className="panel">
              <h3>Alert planner</h3>
              <p className="sub">Suppose teams can only survey the top <b>{q}%</b> of the map ({Math.round((q / 100) * g.rows * g.cols)} cells). Flagged cells are outlined on the maps.</p>
              <input type="range" min={1} max={50} value={q} onChange={(e) => setQ(+e.target.value)} aria-label="Alert area percent" style={{ marginTop: 8 }} />
              {capC ? (
                capC.pos ? (
                  <div style={{ marginTop: 10 }}>
                    <Capture label={M} hit={capC.hit} pos={capC.pos} color="var(--accent)" />
                    <Capture label="Persistence" hit={capP.hit} pos={capP.pos} color="var(--ink)" />
                    <Capture label="Random pick" hit={Math.round((q / 100) * capC.pos)} pos={capC.pos} color="var(--line-2)" approx />
                    <p className="chart-note">Share of the {capC.pos} cells with a recorded locust that fall inside the flagged area. Ties in the risk are broken at random.</p>
                  </div>
                ) : <p className="chart-note" style={{ marginTop: 12 }}>No recorded locust cells in this window, so there is nothing to capture.</p>
              ) : <p className="chart-note" style={{ marginTop: 12 }}>No recorded outcome for this window. The outlined cells are where the model would send surveyors.</p>}
            </section>

            <section className="panel">
              <h3>Highest-risk cells</h3>
              <p className="sub">{meta.horizons[hz]}-day forecast. Click a row to inspect the cell.</p>
              <table className="t compact">
                <thead><tr><th>#</th><th>Location</th><th>{M}</th><th>Pers</th><th>Found</th></tr></thead>
                <tbody>
                  {top.map(({ r, c, v }, i) => (
                    <tr key={`${r}-${c}`} className={cell && cell.r === r && cell.c === c ? 'hl' : ''} onClick={() => select(r, c)} style={{ cursor: 'pointer' }}>
                      <td>{i + 1}</td>
                      <td className="mono" style={{ fontSize: 13.5 }}>{cellLat(g, r).toFixed(2)}°N {cellLon(g, c).toFixed(2)}°E</td>
                      <td>{fmt(v, 2)}</td><td>{fmt(pers[r][c], 2)}</td>
                      <td>{out ? <i className="sw" title={OUT_NAME[out[r][c]]} style={{ background: T.outcome[out[r][c]] }} /> : '–'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>

            <section className="panel">
              <h3>Cell inspector</h3>
              {!cell ? (
                <div className="empty-panel"><div className="t">No cell selected</div><p>Click any cell on a map, or a row in the list, to see its forecasts and the last six months of inputs behind them.</p></div>
              ) : data && (
                <>
                  <p className="sub mono" style={{ color: 'var(--ink)' }}>{cellLat(g, cell.r).toFixed(3)}°N, {cellLon(g, cell.c).toFixed(3)}°E · row {cell.r}, col {cell.c}</p>
                  <table className="t compact" style={{ marginTop: 6 }}>
                    <thead><tr><th>Horizon</th><th>{M}</th><th>Pers</th><th>Found</th></tr></thead>
                    <tbody>
                      {meta.horizons.map((h, j) => (
                        <tr key={h} className={j === hz ? 'hl' : ''}>
                          <td>{h} d</td><td>{fmt(data.model[j][cell.r][cell.c], 2)}</td><td>{fmt(data.persistence[cell.r][cell.c], 2)}</td>
                          <td>{data.outcome?.[j] ? OUT_NAME[data.outcome[j][cell.r][cell.c]] : '–'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {inputs.data ? <CellSeries inputs={inputs.data} cell={cell} /> : <div className="skeleton" style={{ height: 150, marginTop: 12 }} />}
                </>
              )}
            </section>
          </div>
        </>
      )}
    </div>
  )
}

const UNITS = { ndvi: 'NDVI anomaly', wi: 'water index anomaly', sm: 'soil moisture anomaly', temp: 'temperature anomaly', rain: 'rain anomaly' }

function CellSeries({ inputs, cell }) {
  const at = (ci) => inputs.data.map((step) => step[ci][cell.r][cell.c])
  return (
    <div style={{ marginTop: 12 }}>
      <div className="eyebrow" style={{ marginBottom: 4 }}>Inputs, {inputs.steps[0]} → {inputs.steps[inputs.steps.length - 1]}</div>
      {Object.keys(UNITS).map((k) => (
        <div className="spark-row" key={k}>
          <span>{UNITS[k]}</span>
          <Sparkline values={at(inputs.channels.indexOf(k))} />
          <b className="mono">{at(inputs.channels.indexOf(k)).slice(-1)[0].toFixed(1)}σ</b>
        </div>
      ))}
      <ChannelStrip label="sighted (any stage)" values={at(inputs.channels.indexOf('sight_any'))} />
      <ChannelStrip label="surveyed" values={at(inputs.channels.indexOf('surveyed'))} faint />
    </div>
  )
}

const Skel = () => <div className="skeleton" style={{ aspectRatio: '24 / 28' }} />

function MapCard({ id, model, title, sub, loading, foot, scanKey, children }) {
  return (
    <section className={`mapcard${loading ? ' loading' : ''}${model ? ' is-model' : ''}`} aria-label={title}>
      <header><span className="plate-id" aria-hidden="true">{id}</span><h3>{title}</h3></header>
      <div className="mc-sub">{sub}</div>
      <div style={{ position: 'relative' }}>
        {children}
        {!loading && scanKey && <i className="scan" key={scanKey} aria-hidden="true" />}
      </div>
      {foot && <div className="plate-foot">{foot}</div>}
    </section>
  )
}

function Capture({ label, hit, pos, color, approx }) {
  const f = pos ? hit / pos : 0
  return (
    <div className="capture">
      <span>{label}</span>
      <div className="track"><i style={{ transform: `scaleX(${f})`, background: color }} /></div>
      <b className="mono">{approx ? '≈ ' : ''}{Math.round(f * 100)}%</b>
      <small className="mono">{approx ? '' : `${hit}/${pos}`}</small>
    </div>
  )
}
