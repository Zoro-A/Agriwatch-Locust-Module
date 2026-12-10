import React from 'react'

export const Mark = ({ size = 40 }) => (
  <svg width={size} height={size} viewBox="0 0 40 40" className="brand-mark" aria-hidden="true">
    <rect x="5" y="5" width="30" height="30" fill="none" stroke="currentColor" strokeWidth="2" />
    <rect x="15" y="15" width="10" height="10" fill="var(--accent-soft)" />
    <path d="M15 5v30M25 5v30M5 15h30M5 25h30" stroke="currentColor" strokeWidth="1.7" />
  </svg>
)

export const Info = (p) => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" {...p}>
    <circle cx="12" cy="12" r="9.5" /><path d="M12 11v6M12 7.5v.01" />
  </svg>
)
export const Tick = (p) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#116534" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" {...p}><path d="M4 12.5l5 5L20 6.5" /></svg>
)
export const Cross = (p) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#1b2a9e" strokeWidth="2.4" strokeLinecap="round" {...p}><path d="M6 6l12 12M18 6L6 18" /></svg>
)
export const Dot = (p) => (
  <svg width="18" height="18" viewBox="0 0 24 24" {...p}><circle cx="12" cy="12" r="4.5" fill="#5b6877" /></svg>
)
export const Play = () => (<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z" fill="currentColor" /></svg>)
export const Pause = () => (<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5h3v11H3zM8 1.5h3v11H8z" fill="currentColor" /></svg>)
