import { useEffect, useRef } from 'react'
import { api, useLoad } from '../lib/api'
import { categoryLabel } from '../lib/categories'
import { fullDate } from '../lib/format'
import { drawer } from '../lib/ui'
import type { Article } from '../types'
import { CloseIcon, ExternalIcon } from './Icons'
import { MoodMeter } from './MoodMeter'
import { SaveButton } from './SaveButton'
import { ShareMenu } from './ShareMenu'
import { Thumb } from './StoryCard'

export function SummaryDrawer() {
  const article = drawer.use()
  return article ? <Panel key={article.id} article={article} /> : null
}

function Panel({ article }: { article: Article }) {
  const { data, error, loading, retry } = useLoad((signal) => api.summarize(article.url, article.title, article.description, signal), `sum:${article.id}`)
  const panel = useRef<HTMLElement>(null)

  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null
    panel.current?.focus()
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && drawer.close()
    document.addEventListener('keydown', onKey)
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
      previous?.focus()
    }
  }, [])

  const mood = data?.mood ?? article.mood
  return (
    <>
      <div className="dim" onClick={drawer.close} />
      <aside className="drawer" role="dialog" aria-modal="true" aria-label="Flash summary" tabIndex={-1} ref={panel}>
        <div className="dimg">
          <Thumb article={article} className="dimgbg" />
          <button className="close" onClick={drawer.close} aria-label="Close summary"><CloseIcon /></button>
        </div>
        <div className="dbody">
          <div className="srcrow">
            <span className="src">{article.source}</span>
            <span>{categoryLabel(article.category)}</span>
            <span>{fullDate(article.publishedAt)}</span>
            {(data?.readMinutes ?? article.readMinutes) && <span>{data?.readMinutes ?? article.readMinutes} min read</span>}
          </div>
          <h2>{article.title}</h2>

          <div className="eyebrow soft">⚡ Flash summary</div>
          {loading && <div className="sumload" aria-busy="true"><i /><i /><i className="short" /><span className="sub">Reading the article…</span></div>}
          {error && (
            <div className="notice error">
              <p>{error}</p>
              <button className="btn sm" onClick={retry}>Try again</button>
            </div>
          )}
          {data && (
            <>
              <ul className="sumlist">{data.summary.map((line) => <li key={line}>{line}</li>)}</ul>
              {data.basedOn === 'preview' && <p className="sub">We could not read the full article, so this is the publisher’s own preview.</p>}
            </>
          )}

          <MoodMeter mood={mood} />

          <a className="btn primary wide" href={article.url} target="_blank" rel="noopener noreferrer">
            Read the full story on {article.source} <ExternalIcon />
          </a>
          <div className="row2"><ShareMenu article={article} align="left" /><SaveButton article={article} wide /></div>
          <div className="srcline">
            Source: <b>{article.source}</b> · Published {fullDate(article.publishedAt)}
            {data && <> · Summary made automatically from {data.basedOn === 'article' ? 'the article text' : 'the preview'}</>}
          </div>
        </div>
      </aside>
    </>
  )
}
