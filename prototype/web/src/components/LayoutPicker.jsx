import React from 'react'
import { setMapTheme } from '../mapTheme.js'

const layouts = [
  { id: 'field', label: 'Field Atlas', map: 'desert' },
  { id: 'editorial', label: 'Editorial', map: 'forest' },
  { id: 'minimal', label: 'Minimal', map: 'olive' },
]

export function applyAtlasLayout(id) {
  const layout = layouts.find((option) => option.id === id) ?? layouts[0]
  document.documentElement.dataset.atlasLayout = layout.id
  setMapTheme(layout.map)
  return layout.id
}

export function initAtlasLayout() {
  let id
  try { id = localStorage.getItem('agriwatch-layout') } catch { /* The default works with storage blocked. */ }
  applyAtlasLayout(id)
}

export default function LayoutPicker() {
  function changeLayout(event) {
    const id = applyAtlasLayout(event.target.value)
    try { localStorage.setItem('agriwatch-layout', id) } catch { /* Keep the layout for this page. */ }
  }

  return (
    <label className="atlas-layout">
      <span>Layout</span>
      <select aria-label="Atlas layout" defaultValue={document.documentElement.dataset.atlasLayout} onChange={changeLayout}>
        {layouts.map(({ id, label }) => <option key={id} value={id}>{label}</option>)}
      </select>
    </label>
  )
}
