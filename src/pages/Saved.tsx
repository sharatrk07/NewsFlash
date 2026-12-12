import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Empty } from '../components/States'
import { Thumb } from '../components/StoryCard'
import { ExternalIcon, DownloadIcon } from '../components/Icons'
import { MoodChip } from '../components/MoodChip'
import { ShareMenu } from '../components/ShareMenu'
import { drawer } from '../lib/ui'
import { timeAgo } from '../lib/format'
import { averageMood, GOOD_NEWS_MIN, moodColor } from '../lib/mood'
import { collectionsOf, DEFAULT_COLLECTION, downloadCsv, moveSaved, savedStore, toggleSaved, type SavedItem } from '../lib/saved'

function ReadingMood({ items }: { items: SavedItem[] }) {
  const total = items.length
  const count = (test: (score: number) => boolean) => items.filter((i) => test(i.article.mood.score)).length
  const parts = [
    { label: 'Heavy (1–4)', n: count((s) => s <= 4), color: moodColor(2) },
    { label: 'Neutral (5)', n: count((s) => s === 5), color: moodColor(5) },
    { label: 'Positive (6–10)', n: count((s) => s >= GOOD_NEWS_MIN), color: moodColor(8) },
  ]
  const overall = averageMood(items.map((i) => i.article.mood))
  return (
    <aside className="mod">
      <span className="eyebrow soft">Your reading mood</span>
      <div className="bigmood"><span aria-hidden>{overall.emoji}</span><b>{overall.score}</b><small>/10 · {overall.label}</small></div>
      <div className="split" aria-hidden>{parts.map((p) => p.n > 0 && <div key={p.label} style={{ flex: p.n, background: p.color }} />)}</div>
      <div className="legend">{parts.map((p) => <span key={p.label}><i style={{ background: p.color }} />{p.label}: {p.n}/{total}</span>)}</div>
      <p className="sub">{overall.score <= 4 ? 'Your saved stories lean heavy. Maybe add something uplifting.' : overall.score >= 6 ? 'A nice, balanced reading list.' : 'Mostly neutral, fact-based reading.'}</p>
    </aside>
  )
}

export default function Saved() {
  const items = savedStore.use()
  const [tab, setTab] = useState(DEFAULT_COLLECTION)
  const collections = collectionsOf(items)
  const current = collections.includes(tab) ? tab : DEFAULT_COLLECTION
  const shown = items.filter((i) => i.collection === current)

  const move = (id: string, value: string) => {
    if (value === '__new') {
      const name = window.prompt('Name for the new collection')
      if (name?.trim()) { moveSaved(id, name); setTab(name.trim().slice(0, 30)) }
    } else moveSaved(id, value)
  }

  return (
    <>
      <div className="page-h">
        <h1>Saved stories</h1>
        <p>{items.length ? `${items.length} saved on this device` : 'Stories you save are kept in this browser.'}</p>
      </div>
      {!items.length ? (
        <Empty title="Nothing saved yet">Press “Save” on any story to keep it here. <Link to="/">Browse the front page</Link>.</Empty>
      ) : (
        <div className="top2 saved">
          <div className="col">
            <div className="tabs">
              {collections.map((c) => <button key={c} className={`chip${c === current ? ' on' : ''}`} onClick={() => setTab(c)}>{c} ({items.filter((i) => i.collection === c).length})</button>)}
              <button className="btn sm" onClick={() => downloadCsv(items)}><DownloadIcon /> Export CSV</button>
            </div>
            <div className="slist">
              {shown.map(({ article, savedAt }) => (
                <div className="srow" key={article.id}>
                  <Thumb article={article} className="st" />
                  <div className="si">
                    <h4>{article.title}</h4>
                    <div className="meta"><b>{article.source}</b> · saved {timeAgo(savedAt)} <MoodChip mood={article.mood} /></div>
                    <div className="actions">
                      <button className="btn sm" onClick={() => drawer.open(article)}>⚡ Flash summary</button>
                      <a className="btn sm" href={article.url} target="_blank" rel="noopener noreferrer">Full story <ExternalIcon /></a>
                      <ShareMenu article={article} />
                      <select aria-label="Move to collection" value={current} onChange={(e) => move(article.id, e.target.value)}>
                        {collections.map((c) => <option key={c}>{c}</option>)}
                        <option value="__new">+ New collection…</option>
                      </select>
                      <button className="btn sm" onClick={() => toggleSaved(article)}>Remove</button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
          <ReadingMood items={items} />
        </div>
      )}
    </>
  )
}
