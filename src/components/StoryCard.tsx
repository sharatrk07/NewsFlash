import { useState } from 'react'
import { categoryLabel } from '../lib/categories'
import { timeAgo } from '../lib/format'
import type { Article } from '../types'
import { ClockIcon, ExternalIcon } from './Icons'
import { MoodChip } from './MoodChip'

export function Thumb({ article, className = 'thumb' }: { article: Article; className?: string }) {
  const [broken, setBroken] = useState(false)
  return (
    <div className={className}>
      {article.image && !broken && <img src={article.image} alt="" loading="lazy" onError={() => setBroken(true)} />}
      {(!article.image || broken) && <span className="noimg" aria-hidden>{article.mood.emoji}</span>}
    </div>
  )
}

export function StoryCard({ article }: { article: Article }) {
  return (
    <article className="card">
      <div className="thumbwrap">
        <Thumb article={article} />
        <span className="tag">{categoryLabel(article.category)}</span>
        <MoodChip mood={article.mood} />
      </div>
      <div className="cbody">
        <h3>{article.title}</h3>
        <div className="meta">
          <b>{article.source}</b> · {timeAgo(article.publishedAt)}
          {article.readMinutes && <> · <ClockIcon className="mini" /> {article.readMinutes} min read</>}
        </div>
        <div className="actions">
          <a className="btn sm" href={article.url} target="_blank" rel="noopener noreferrer">
            Full story <ExternalIcon />
          </a>
        </div>
      </div>
    </article>
  )
}
