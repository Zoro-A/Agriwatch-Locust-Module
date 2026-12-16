import { useSyncExternalStore } from 'react'

/**
 * Map styles. Each theme restyles every grid map (risk, outcome, counts, inputs) and the thumbnails.
 * risk / pos / neg are colour stops [t, hex]. `bins` (optional) makes the risk scale a set of labelled classes:
 * colour stops are then a step function and the legend lists each class.
 * outcome colours: 0 unknown, 1 survey found none, 2 locust recorded.
 */
const stepStops = (breaks, colors) => {
  const out = []
  colors.forEach((c, i) => { out.push([i === 0 ? 0 : breaks[i - 1], c]); out.push([i === colors.length - 1 ? 1 : breaks[i], c]) })
  return out
}
const BREAKS = [0.1, 0.25, 0.5, 0.75]
const binLabels = (colors) => ['Low  < 0.10', 'Guarded  0.10 – 0.25', 'Elevated  0.25 – 0.50', 'High  0.50 – 0.75', 'Very high  ≥ 0.75'].map((label, i) => ({ label, color: colors[i] }))

const OR = ['#fef0d9', '#fdcc8a', '#fc8d59', '#e34a33', '#b30000']
const BL = ['#eff3ff', '#c6dbef', '#6baed6', '#2171b5', '#08306b']
const GR = ['#f2f2f2', '#d0d0d0', '#969696', '#525252', '#111111']

const COMMON = {
  dark: false, bg: '#ffffff', frame: '#0d1217',
  neg: [[0, '#f1f8f4'], [0.2, '#cfe9dc'], [0.55, '#55ad8c'], [1, '#14573f']],
  grid: 'rgba(255,255,255,0.7)', axis: '#2f3943', label: '#0d1217', halo: 'rgba(255,255,255,0.92)',
  flag: ['#0d1217', null], select: ['#ffffff', '#0d1217'],
}

export const THEMES = {
  // Default for the Field Atlas layout: sand -> ochre -> oxblood for risk, so high risk reads as "hot" and
  // recorded locusts share the very-high red; survey absences are sage, so they never look like low risk.
  desert: {
    ...COMMON, name: 'Desert heat', bg: '#fffefa', frame: '#171a16', grid: 'rgba(80,45,20,0.12)',
    bins: binLabels(['#fbf2d0', '#f2c66d', '#e3893b', '#bf4526', '#6d1714']),
    risk: stepStops(BREAKS, ['#fbf2d0', '#f2c66d', '#e3893b', '#bf4526', '#6d1714']),
    pos: [[0, '#faf6e9'], [0.25, '#f2c66d'], [0.65, '#bf4526'], [1, '#6d1714']],
    outcome: { 0: '#ebe8dc', 1: '#b9d6c4', 2: '#6d1714' },
    flag: ['#1c2a33', '#fffefa'],
  },
  atlas: {
    ...COMMON, name: 'Atlas teal', bg: '#fffefa', frame: '#171a16', grid: 'rgba(27,49,40,0.14)',
    bins: binLabels(['#fff8b6', '#9ed4cd', '#398d8a', '#144c4a', '#101511']),
    risk: stepStops(BREAKS, ['#fff8b6', '#9ed4cd', '#398d8a', '#144c4a', '#101511']),
    pos: [[0, '#f9f7ea'], [0.25, '#9ed4cd'], [0.65, '#398d8a'], [1, '#144c4a']],
    outcome: { 0: '#f1efe4', 1: '#fff8b6', 2: '#101511' },
    flag: ['#a3271a', '#fffefa'],
  },
  forest: {
    ...COMMON, name: 'Forest', bg: '#fffefa', grid: 'rgba(31,75,64,0.15)',
    risk: [[0, '#eff6ee'], [0.25, '#b9d9cc'], [0.5, '#62a993'], [0.75, '#166d56'], [1, '#00382b']],
    pos: [[0, '#eff6ee'], [0.35, '#b9d9cc'], [0.65, '#62a993'], [1, '#00382b']],
    outcome: { 0: '#f5f8f3', 1: '#c3ded2', 2: '#0a614b' },
  },
  olive: {
    ...COMMON, name: 'Olive', grid: 'rgba(79,88,28,0.13)',
    risk: [[0, '#fffedb'], [0.25, '#f1efad'], [0.5, '#cdd569'], [0.75, '#96ac36'], [1, '#576e0d']],
    pos: [[0, '#faf8ef'], [0.3, '#dbba9d'], [0.65, '#ac5939'], [1, '#49160a']],
    outcome: { 0: '#fafaf4', 1: '#bac6b4', 2: '#481106' },
    flag: ['#133f33', null],
  },
  classes: {
    ...COMMON, name: 'Risk classes', bins: binLabels(OR), risk: stepStops(BREAKS, OR),
    pos: [[0, '#fff8dc'], [0.15, '#fde08b'], [0.5, '#e0521e'], [1, '#4a0a12']],
    outcome: { 0: '#e6e9ee', 1: '#a8dcc2', 2: '#1f2937' },
  },
  heat: {
    ...COMMON, name: 'Smooth heat',
    risk: [[0, '#fef0d9'], [0.08, '#fdd49e'], [0.25, '#fc8d59'], [0.5, '#e34a33'], [0.75, '#b30000'], [1, '#600000']],
    pos: [[0, '#fff8dc'], [0.15, '#fde08b'], [0.5, '#e0521e'], [1, '#4a0a12']],
    outcome: { 0: '#e6e9ee', 1: '#a8dcc2', 2: '#1f2937' },
  },
  blues: {
    ...COMMON, name: 'Blues', bins: binLabels(BL), risk: stepStops(BREAKS, BL),
    pos: [[0, '#fdf1e4'], [0.2, '#f9d0a6'], [0.5, '#e07a2c'], [1, '#6b2a05']],
    outcome: { 0: '#e6e9ee', 1: '#a8dcc2', 2: '#c2410c' },
  },
  grey: {
    ...COMMON, name: 'Greyscale (print)', bins: binLabels(GR), risk: stepStops(BREAKS, GR),
    pos: [[0, '#f2f2f2'], [0.2, '#d0d0d0'], [0.55, '#737373'], [1, '#111111']],
    outcome: { 0: '#e6e9ee', 1: '#9ecae1', 2: '#d7301f' },
    flag: ['#d7301f', null],
  },
}
export const THEME_ORDER = ['desert', 'atlas', 'forest', 'olive', 'classes', 'heat', 'blues', 'grey']

// The demo always opens on the YlOrRd risk classes; other styles last only for the current page load.
let current = 'classes'
const subs = new Set()
export function setMapTheme(id) {
  current = id
  subs.forEach((f) => f())
}
const subscribe = (f) => { subs.add(f); return () => subs.delete(f) }
export const useMapTheme = () => {
  const id = useSyncExternalStore(subscribe, () => current)
  return { id, ...THEMES[id] }
}

/** Kept for the diverging scales: neutral ends become dark only in a dark theme (none shipped now). */
export function adaptStops(stops, theme) {
  if (!theme.dark) return stops
  return stops
}
export const rampCss = (stops) => `linear-gradient(90deg, ${stops.map(([t, c]) => `${c} ${t * 100}%`).join(', ')})`
