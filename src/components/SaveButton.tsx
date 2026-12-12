import { isStorySaved, savedStore, toggleSaved } from '../lib/saved'
import type { Article } from '../types'
import { BookmarkIcon } from './Icons'

export function SaveButton({ article, wide = false }: { article: Article; wide?: boolean }) {
  const saved = isStorySaved(savedStore.use(), article.id)
  return (
    <button type="button" className={`btn sm${saved ? ' on' : ''}${wide ? ' wide' : ''}`} aria-pressed={saved} onClick={() => toggleSaved(article)}>
      <BookmarkIcon fill={saved ? 'currentColor' : 'none'} /> {saved ? 'Saved' : 'Save'}
    </button>
  )
}
