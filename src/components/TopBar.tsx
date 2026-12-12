import { useEffect, useRef, useState } from 'react'
import { NavLink, useNavigate, useSearchParams } from 'react-router-dom'
import { CATEGORIES } from '../lib/categories'
import { regionStore, themeStore } from '../lib/prefs'
import { savedStore } from '../lib/saved'
import { BookmarkIcon, BoltIcon, MoonIcon, SearchIcon, SparkIcon, SunIcon } from './Icons'

export function TopBar() {
  const theme = themeStore.use()
  const savedCount = savedStore.use().length
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [text, setText] = useState(params.get('q') ?? '')
  const input = useRef<HTMLInputElement>(null)

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement
      if (event.key === '/' && !['INPUT', 'TEXTAREA'].includes(target.tagName)) {
        event.preventDefault()
        input.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  return (
    <header className="topbar">
      <div className="wrap nav">
        <NavLink to="/" className="logo" aria-label="NewsFlash home">
          <span><BoltIcon /></span><strong>News<b>Flash</b></strong>
        </NavLink>
        <nav aria-label="Categories">
          {CATEGORIES.slice(0, 6).map((c) => (
            <NavLink key={c.id} to={`/c/${c.id}`} className="pill">{c.label}</NavLink>
          ))}
          <NavLink to="/briefing" className="pill brief"><SparkIcon className="mini" /> 5-min briefing</NavLink>
        </nav>
        <form
          className="search"
          role="search"
          onSubmit={(event) => {
            event.preventDefault()
            if (text.trim()) navigate(`/search?q=${encodeURIComponent(text.trim())}`)
          }}
        >
          <SearchIcon />
          <input ref={input} value={text} onChange={(e) => setText(e.target.value)} placeholder="Search news" aria-label="Search news" maxLength={80} />
          <kbd>/</kbd>
        </form>
        <NavLink to="/saved" className="btn savedbtn" aria-label={`Saved stories (${savedCount})`}>
          <BookmarkIcon /> Saved {savedCount > 0 && <em>{savedCount}</em>}
        </NavLink>
        <button className="ib" onClick={() => themeStore.set(theme === 'dark' ? 'light' : 'dark')} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}>
          {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
        </button>
      </div>
    </header>
  )
}

export function RegionSwitch() {
  const region = regionStore.use()
  return (
    <div className="region" role="group" aria-label="Region">
      {(['in', 'us'] as const).map((r) => (
        <button key={r} type="button" aria-pressed={region === r} className={region === r ? 'on' : ''} onClick={() => regionStore.set(r)}>
          {r === 'in' ? '🇮🇳 India' : '🇺🇸 US'}
        </button>
      ))}
    </div>
  )
}
