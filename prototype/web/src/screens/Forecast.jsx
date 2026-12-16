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
  const [known, setKnown] = useState(false)   // alert planner: rank surveyed cells only (the reported metric)
  const hz = sel.hz, cell = sel.cell
  const st = data?.stats?.[hz]
  const out = data?.outcome?.[hz] ?? null
  const risk = data?.model?.[hz]
  const pers = data?.persistence

  const onKnown = known && !!out
  const flagsC = useMemo(() => (risk ? topFlags(risk, q / 100, onKnown ? out : null) : null), [risk, q, onKnown, out])
  const flagsP = useMemo(() => (pers ? topFlags(pers, q / 100, onKnown ? out : null) : null), [pers, q, onKnown, out])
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
  const flagged = flagsC ? flagsC.n : Math.round((q / 100) * g.rows * g.cols)

  return (
    <div className="screen forecast-screen">
      <OriginBar meta={meta} sel={sel} setSel={setSel} info={data} targetWindow={winLabel} />
      <header className="forecast-head">
        <h1>Forecast comparison</h1>
        <span className="eyebrow">{g.rows} × {g.cols} cells · {g.lat.join('–')}°N, {g.lon.join('–')}°E</span>
        <label className="check-inline"><input type="checkbox" checked={grey} onChange={(e) => setGrey(e.target.checked)} disabled={!out} /> Shade unknown cells on risk maps</label>
      </header>
      <dl className="forecast-summary" aria-label="Forecast results" aria-live="polite">
        <div><dt>Selected date · {M} PR-AUC</dt><dd className="rs">{fmt(st?.pr_model)}</dd><small>{meta.horizons[hz]} days ahead</small></div>
        <div><dt>Selected date · persistence</dt><dd>{fmt(st?.pr_persistence)}</dd><small>{diff == null ? 'PR-AUC' : `${diff >= 0 ? '+' : ''}${fmt(diff)} for ${M}`}</small></div>
        <div><dt>Selected window · known / positive</dt><dd>{st ? `${st.known} / ${st.pos}` : '–'}</dd><small>{chance == null ? 'Survey labels' : `${fmt(chance * 100, 1)}% positive among known cells`}</small></div>
        <div><dt>Pooled PR-AUC · 2019–2020</dt><dd><span className="rs">{fmt(decM?.ens)}</span> vs {fmt(decP?.mean)}</dd><small>{M} ensemble vs persistence</small></div>
      </dl>

      {err ? <div className="callout" style={{ marginTop: 20 }}><p><b>Could not load this forecast.</b> {err}</p></div> : (
        <>
          <div className="maps">
            <MapCard model title={`${M} forecast`} sub={`+${meta.horizons[hz]} days`} loading={loading}
              foot={<><span>outlined: top <b>{q}%</b> ({flagged} cells)</span><span>{meta.model.seeds.length} seeds averaged</span></>}>
              {data ? <GridMap grid={g} values={risk} mask={grey ? out : null} flags={flagsC} selected={cell} onSelect={select} describe={describe} /> : <Skel />}
            </MapCard>
            <MapCard title="Persistence rule" sub="Sightings only" loading={loading}
              foot={<><span>outlined: top <b>{q}%</b></span><span>the rule to beat</span></>}>
              {data ? <GridMap grid={g} values={pers} mask={grey ? out : null} flags={flagsP} selected={cell} onSelect={select} describe={describe} /> : <Skel />}
            </MapCard>
            <MapCard title="Recorded outcome" sub={winLabel ?? 'No survey window'} loading={loading}
              foot={st?.known ? <><span><b>{st.known}</b> known cells</span><span><b>{st.pos}</b> with locust</span></> : <span>no survey records</span>}>
              {data && out ? <GridMap grid={g} values={out} kind="outcome" selected={cell} onSelect={select} describe={describe} /> : (
                <div className="empty-map">
                  {data ? <div><div className="t">Nothing to compare yet</div><p>This window has not happened, or has no records. It is a prediction, not a result.</p></div> : <Skel />}
                </div>
              )}
            </MapCard>
          </div>

          <div className="forecast-legends">
            <RiskLegend />
            <div className="legend" aria-label="Recorded outcome legend">
              <span><i className="sw hatch" style={{ backgroundColor: T.outcome[0] }} /> Unknown</span>
              <span><i className="sw" style={{ background: T.outcome[1] }} /> Surveyed absent</span>
              <span><i className="sw" style={{ background: T.outcome[2] }} /> Locusts recorded</span>
            </div>
          </div>

          <div className="panels">
            <section className="panel">
              <h3>Alert planner</h3>
              <p className="sub">{onKnown
                ? <>Rank only the <b>{st?.known}</b> surveyed cells and flag the top <b>{q}%</b> ({flagged} cells). This is how the reported recall is scored.</>
                : <>Suppose teams can only survey the top <b>{q}%</b> of the map ({flagged} cells). Flagged cells are outlined on the maps.</>}</p>
              <input type="range" min={1} max={50} value={q} onChange={(e) => setQ(+e.target.value)} aria-label="Alert area percent" style={{ marginTop: 8 }} />
              <label className="check-inline" style={{ marginTop: 8 }}><input type="checkbox" checked={onKnown} onChange={(e) => setKnown(e.target.checked)} disabled={!out} /> Surveyed cells only (as in the reported metric)</label>
              {capC ? (
                capC.pos ? (
                  <div style={{ marginTop: 10 }}>
                    <Capture label={M} hit={capC.hit} pos={capC.pos} color="var(--accent)" />
                    <Capture label="Persistence" hit={capP.hit} pos={capP.pos} color="var(--ink)" />
                    <Capture label="Random pick" hit={Math.round((q / 100) * capC.pos)} pos={capC.pos} color="var(--line-2)" approx />
                    <p className="chart-note">Share of the {capC.pos} cells with a recorded locust that fall inside the flagged area. Ties in the risk are broken at random.{onKnown ? '' : ' Across the whole map, flags on unsurveyed cells use up the budget but can never count as hits.'}</p>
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

function MapCard({ model, title, sub, loading, foot, children }) {
  return (
    <section className={`mapcard${loading ? ' loading' : ''}${model ? ' is-model' : ''}`} aria-label={title}>
      <header><h3>{title}</h3><span>{sub}</span></header>
      {children}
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
