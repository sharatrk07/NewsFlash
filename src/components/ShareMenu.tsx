import { useEffect, useRef, useState } from 'react'
import { SHARE_TARGETS } from '../lib/share'
import type { Article } from '../types'
import { CopyIcon, ShareIcon } from './Icons'

export function ShareMenu({ article, align = 'left' }: { article: Article; align?: 'left' | 'right' }) {
  const [open, setOpen] = useState(false)
  const [copied, setCopied] = useState(false)
  const box = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
    const close = (event: MouseEvent | KeyboardEvent) => {
      if (event instanceof KeyboardEvent ? event.key === 'Escape' : !box.current?.contains(event.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', close)
    document.addEventListener('keydown', close)
    return () => {
      document.removeEventListener('mousedown', close)
      document.removeEventListener('keydown', close)
    }
  }, [open])

  const start = async () => {
    if (typeof navigator.share === 'function') {
      try {
        await navigator.share({ title: article.title, text: `${article.title} (${article.source})`, url: article.url })
        return
      } catch (problem) {
        if (problem instanceof DOMException && problem.name === 'AbortError') return
      }
    }
    setOpen((o) => !o)
  }

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(article.url)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      window.prompt('Copy this link', article.url)
    }
  }

  return (
    <div className="share" ref={box}>
      <button type="button" className="btn sm" onClick={start} aria-haspopup="menu" aria-expanded={open}>
        <ShareIcon /> Share
      </button>
      {open && (
        <div className={`menu ${align}`} role="menu">
          <button type="button" role="menuitem" onClick={copy}><CopyIcon /> {copied ? 'Link copied' : 'Copy link'}</button>
          {SHARE_TARGETS.map((t) => (
            <a key={t.id} role="menuitem" href={t.href(article)} target="_blank" rel="noopener noreferrer" onClick={() => setOpen(false)}>{t.label}</a>
          ))}
        </div>
      )}
    </div>
  )
}
