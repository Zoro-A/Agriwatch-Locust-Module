import React from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/archivo/standard.css'
import '@fontsource-variable/jetbrains-mono'
import './styles.css'
import './tools.css'
import './landing.css'
import App from './App.jsx'
import Landing from './Landing.jsx'

// "/" is the landing page, "/app" the six-tool dashboard. Old links such as "/#/backtest" still open the tool.
const isApp = window.location.pathname.startsWith('/app')
const toTool = () => {
  const { hash } = window.location
  if (/^#\/(forecast|inputs|whatif|backtest|models|labels)\b/.test(hash)) window.location.replace(`/app${hash}`)
}
if (!isApp) { toTool(); window.addEventListener('hashchange', toTool) }

createRoot(document.getElementById('root')).render(isApp ? <App /> : <Landing />)
