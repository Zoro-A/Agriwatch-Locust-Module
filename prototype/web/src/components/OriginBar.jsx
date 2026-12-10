import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Pause, Play } from './Icons.jsx'
import { niceDate } from '../util.js'

/** Sticky control strip shared by the tools: forecast origin, replay/live mode, horizon. */
export default function OriginBar({ meta, sel: sel0, setSel, info, horizon = true, lockMode = null, targetWindow }) {
  const sel = lockMode ? { ...sel0, mode: lockMode } : sel0
  const lists = useMemo(() => ({
    replay: meta.origins.filter((o) => o.replay).map((o) => o.date),
    live: meta.origins.map((o) => o.date),
  }), [meta])
  const list = lists[sel.mode]
  const idx = Math.max(0, list.indexOf(sel.origin))
  const [playing, setPlaying] = useState(false)
  const idxRef = useRef(idx); idxRef.current = idx

  useEffect(() => {
    if (!playing) return
    const t = setInterval(() => {
      if (idxRef.current >= list.length - 1) { setPlaying(false); return }
      setSel({ origin: list[idxRef.current + 1] })
    }, 1300)
    return () => clearInterval(t)
  }, [playing, list])

  function switchMode(m) {
    if (m === sel.mode) return
    setPlaying(false)
    const t = Date.parse(sel.origin)
    const next = lists[m].reduce((b, d) => (Math.abs(Date.parse(d) - t) < Math.abs(Date.parse(b) - t) ? d : b), lists[m][0])
    setSel({ mode: m, origin: next })
  }

  const cutIdx = list.findIndex((d) => d >= meta.model.cutoff)
  const fellBack = info && sel.mode === 'replay' && info.mode === 'live'

  return (
    <div className="originbar">
      <div className="studio-bar">
        <div className="origin-read">
          <div className="eyebrow">Origin</div>
          <div className="d">{niceDate(sel.origin)}</div>
        </div>
        <div className="slider-wrap">
          <input type="range" min={0} max={list.length - 1} value={idx} aria-label="Forecast origin"
            aria-valuetext={niceDate(list[idx])}
            onChange={(e) => { setPlaying(false); setSel({ origin: list[+e.target.value] }) }} />
          <div className="slider-ends">
            <span>{niceDate(list[0])}</span>
            {sel.mode === 'live' && <span style={{ color: 'var(--accent-ink)' }}>▲ model cut-off {meta.model.cutoff}</span>}
            <span>{niceDate(list[list.length - 1])}</span>
          </div>
        </div>
        <div className="origin-actions">
          {sel.mode === 'replay' && (
            <button className="btn ghost" onClick={() => { if (!playing && idx >= list.length - 1) setSel({ origin: list[0] }); setPlaying((p) => !p) }}
              aria-label={playing ? 'Pause' : 'Play through 2019–2020'}>
              {playing ? <Pause /> : <Play />}{playing ? 'Pause' : 'Play'}
            </button>
          )}
          {!lockMode && <div className="seg" role="group" aria-label="Mode">
            <button aria-pressed={sel.mode === 'replay'} onClick={() => switchMode('replay')} title="Stored forecast from the rolling evaluation">Replay</button>
            <button aria-pressed={sel.mode === 'live'} onClick={() => switchMode('live')} title="Run the final trained network now">Live</button>
          </div>}
          {lockMode && <span className="origin-mode">Live inference</span>}
        </div>
        {horizon && (
          <div className="seg origin-horizons" role="group" aria-label="Horizon">
            {meta.horizons.map((h, j) => <button key={h} aria-label={`${h} days ahead`} aria-pressed={sel.hz === j} onClick={() => setSel({ hz: j })}>{h}d</button>)}
          </div>
        )}
        {targetWindow && <div className="origin-target"><span>Target window</span> <b>{targetWindow}</b></div>}
      </div>
      <div className="origin-status" aria-live="polite">
        {sel.mode === 'replay' && info && !fellBack && <span>Replay · out-of-sample</span>}
        {fellBack && <span className="pill warn">Stored forecast unavailable · showing Live</span>}
        {(sel.mode === 'live' || fellBack) && info?.in_training && <span className="pill warn">Training-period example</span>}
        {(sel.mode === 'live' || fellBack) && info && !info.in_training && <span>Final model · after cut-off</span>}
      </div>
    </div>
  )
}
