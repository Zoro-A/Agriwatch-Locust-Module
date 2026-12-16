import React, { useEffect, useMemo, useState } from 'react'
import GridMap, { RISK_STOPS, cellLat, cellLon, rampCss } from '../components/GridMap.jsx'
import MiniMap from '../components/MiniMap.jsx'
import OriginBar from '../components/OriginBar.jsx'
import { Pause, Play } from '../components/Icons.jsx'
import { useForecast, useInputs } from '../hooks.js'
import { adaptStops, useMapTheme } from '../mapTheme.js'
import { fmt, niceDate } from '../util.js'

// One palette per input, so channels read apart at a glance. Diverging scales: brown/blue = below the norm,
// white = normal. Binary layers: one colour each, so a sighting never looks like a survey or a MODIS mask.
const div = (lo, lo2, hi2, hi) => [[0, lo], [0.25, lo2], [0.5, '#f6f5f0'], [0.75, hi2], [1, hi]]
const bin = (off, on) => [[0, off], [1, on]]
const P = {
  ndvi: div('#8c510a', '#dfc27d', '#a6d96a', '#1a7837'),   // dry brown -> vegetation green
  wi: div('#8c510a', '#dfc27d', '#80cdc1', '#01665e'),     // dry brown -> water teal
  sm: div('#a6611a', '#dfc27d', '#92c5de', '#0571b0'),     // dry brown -> wet blue
  temp: div('#2166ac', '#92c5de', '#f4a582', '#b2182b'),   // cooler blue -> warmer red
  rain: div('#8c510a', '#dfc27d', '#9ebcda', '#3f2d8f'),   // drier brown -> wetter indigo
  modis: bin('#f1f3f6', '#4b5563'),
  sight: bin('#f8f0ee', '#a50f15'),
  breed: bin('#f7eff6', '#7a0177'),
  survey: bin('#eef4f9', '#1f5f8b'),
}

const CH = {
  ndvi: { name: 'NDVI anomaly', unit: 'σ', stops: P.ndvi, vmax: 3, div: true, src: 'MODIS', d: 'Vegetation greenness against the 2001–2019 norm for the same time of year. Green is greener than normal, brown is browner.' },
  wi: { name: 'Water-index anomaly', unit: 'σ', stops: P.wi, vmax: 3, div: true, src: 'MODIS', d: 'A near-infrared / mid-infrared water index. Teal is a wetter surface than normal, brown is drier.' },
  sm: { name: 'Soil-moisture anomaly', unit: 'σ', stops: P.sm, vmax: 3, div: true, src: 'ERA5-Land', d: 'Soil moisture against the norm. Blue is wetter than normal, brown drier. Wet soil is where locust eggs can develop.' },
  temp: { name: 'Temperature anomaly', unit: 'σ', stops: P.temp, vmax: 3, div: true, src: 'ERA5-Land', d: '2 m air temperature against the norm. Red is warmer than normal, blue cooler.' },
  rain: { name: 'Rain anomaly', unit: 'σ', stops: P.rain, vmax: 3, div: true, src: 'ERA5-Land', d: 'Rainfall against the norm for this time of year. Indigo is wetter than normal, brown drier.' },
  modis_observed: { name: 'MODIS observed', unit: '', stops: P.modis, vmax: 1, src: 'MODIS', d: 'Grey where the satellite saw enough valid pixels. Where it did not, the anomaly is set to zero and this mask says so.' },
  sight_any: { name: 'Sightings, any stage', unit: '', stops: P.sight, vmax: 1, src: 'FAO', d: 'Red where a locust record fell in the cell during that 16-day step.' },
  sight_breeding: { name: 'Sightings, hopper / band', unit: '', stops: P.breed, vmax: 1, src: 'FAO', d: 'Purple where a breeding-stage record (hoppers or bands) fell in the cell.' },
  surveyed: { name: 'Surveyed', unit: '', stops: P.survey, vmax: 1, src: 'FAO', d: 'Blue where any survey was made, whatever it found. Tells the network where observers were.' },
}

export default function Inputs({ meta, sel, setSel, go }) {
  const g = meta.grid
  const { data: inp, loading } = useInputs(sel.origin)
  const fc = useForecast(sel.origin, sel.mode)
  const [ch, setCh] = useState('ndvi')
  const [step, setStep] = useState(11)
  const [playing, setPlaying] = useState(false)
  const c = CH[ch]
  const T = useMapTheme()

  useEffect(() => {
    if (!playing) return
    const t = setInterval(() => setStep((s) => (s + 1) % 12), 650)
    return () => clearInterval(t)
  }, [playing])

  const ci = inp ? inp.channels.indexOf(ch) : -1
  const field = inp && ci >= 0 ? inp.data[step][ci] : null
  const stats = useMemo(() => {
    if (!field) return null
    const flat = field.flat()
    if (!c.div) return { a: `${flat.reduce((s, v) => s + v, 0)} of ${flat.length}`, l: 'cells flagged in this step' }
    const mean = flat.reduce((s, v) => s + v, 0) / flat.length
    return { a: `${mean >= 0 ? '+' : ''}${mean.toFixed(2)}σ`, l: `mean over the map · range ${Math.min(...flat).toFixed(1)} to ${Math.max(...flat).toFixed(1)}σ` }
  }, [field, c])

  const cell = sel.cell
  return (
    <div className="screen">
      <div className="tool-title"><h1>Inputs</h1><p>The 12 maps per channel the network receives for this forecast date. Step through six months of history, channel by channel.</p></div>
      <OriginBar meta={meta} sel={sel} setSel={setSel} info={fc.data} />

      <div className="inputs-grid">
        <nav className="chlist" aria-label="Input channels">
          {Object.entries(CH).map(([k, v], i) => (
            <React.Fragment key={k}>
              <button className={k === ch ? 'on' : ''} aria-pressed={k === ch} onClick={() => setCh(k)}>
                <span className="src">{v.src}</span>
                <span className="nm">{v.name}</span>
              </button>
              {i === 4 && <div className="divider" />}
            </React.Fragment>
          ))}
          <div className="chnote">Plus sin / cos of the month, so the network knows the season{meta.model.variant === 'sight_month_pers' ? ', and the persistence map it starts from' : ''}. {meta.model.channels} channels in all.</div>
        </nav>

        <section className="mapcard" style={{ minWidth: 0 }}>
          <header style={{ justifyContent: 'space-between' }}>
            <h3>{c.name}</h3>
            <span className="mono" style={{ fontSize: 13.5, color: 'var(--ink-3)' }}>{inp ? `step ${step + 1} of 12 · ends ${niceDate(inp.steps[step])}` : ''}</span>
          </header>
          <div className="mc-sub">{c.d}</div>
          {field ? (
            <GridMap grid={g} values={field} kind="field" stops={c.stops} vmax={c.vmax} diverging={!!c.div} selected={cell} maxHeight={425}
              onSelect={(r, cc) => setSel({ cell: { r, c: cc } })}
              describe={(r, cc) => (
                <>
                  <div className="mono" style={{ color: 'var(--gold)' }}>{cellLat(g, r).toFixed(3)}°N {cellLon(g, cc).toFixed(3)}°E</div>
                  <div>{c.name} <b>{c.div ? `${field[r][cc].toFixed(2)}σ` : field[r][cc] ? 'yes' : 'no'}</b></div>
                </>
              )} />
          ) : <div className="skeleton" style={{ aspectRatio: '24 / 28' }} />}
          <div className="legend" style={{ marginTop: 10, gap: 12 }}>
            {c.div ? (<>
              <span className="mono" style={{ fontSize: 12.5 }}>−{c.vmax}σ</span><span style={{ width: 170, height: 10, borderRadius: 5, border: '1px solid rgba(0,0,0,.14)', background: rampCss(adaptStops(c.stops, T)) }} /><span className="mono" style={{ fontSize: 12.5 }}>+{c.vmax}σ</span>
            </>) : (<><span><i className="sw" style={{ background: c.stops[1][1] }} /> yes</span><span><i className="sw" style={{ background: c.stops[0][1], boxShadow: 'inset 0 0 0 1px rgba(0,0,0,.14)' }} /> no</span></>)}
            {stats && <span style={{ marginLeft: 'auto' }}><b>{stats.a}</b>&nbsp;<span style={{ color: 'var(--ink-3)' }}>{stats.l}</span></span>}
          </div>
        </section>

        <aside className="panel input-output">
          <h3>Forecast output</h3>
          <p className="sub">{meta.model.code} risk, {meta.horizons[sel.hz]} days ahead, for the same date.</p>
          {fc.data ? <MiniMap values={fc.data.model[sel.hz]} stops={RISK_STOPS} width={200} /> : <div className="skeleton" style={{ height: 230, maxWidth: 200 }} />}
          <button className="btn ghost sm" onClick={() => go('forecast')}>Open forecast</button>
        </aside>
        <section className="panel input-timeline">
          <h3>12-step input sequence</h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <button className="btn ghost" onClick={() => setPlaying((p) => !p)} aria-label={playing ? 'Pause' : 'Play history'}>{playing ? <Pause /> : <Play />}</button>
            <input type="range" min={0} max={11} value={step} onChange={(e) => { setPlaying(false); setStep(+e.target.value) }} aria-label="Input step" />
          </div>
          <div className="slider-ends"><span>{inp ? niceDate(inp.steps[0]) : ''}</span><span>{inp ? niceDate(inp.steps[11]) : ''}</span></div>
          <div className="film" aria-label="Filmstrip of the 12 input steps">
            {inp && inp.data.map((s, i) => (
              <MiniMap key={i} values={s[ci]} stops={c.stops} vmax={c.vmax} diverging={!!c.div} width={56} active={i === step} onClick={() => { setPlaying(false); setStep(i) }} label={`Step ${i + 1}`} />
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}
