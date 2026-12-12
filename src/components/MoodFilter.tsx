import type { CSSProperties } from 'react'
import { GOOD_NEWS_MIN, MOOD_COLORS, MOOD_EMOJI, MOOD_LABELS } from '../lib/mood'
import { moodMinStore } from '../lib/prefs'

export function MoodFilter() {
  const min = moodMinStore.use()
  return (
    <div className="mf">
      <label htmlFor="mood-steps">Mood</label>
      <span className="e" aria-hidden>{MOOD_EMOJI[0]}</span>
      <div className="steps" id="mood-steps" role="group" aria-label="Show stories with at least this mood">
        {MOOD_COLORS.map((color, index) => (
          <button
            key={color}
            type="button"
            className={index + 1 >= min ? 'sel' : ''}
            style={{ '--c': color } as CSSProperties}
            aria-pressed={index + 1 === min}
            aria-label={`${index + 1} ${MOOD_LABELS[index]}`}
            title={`${index + 1} · ${MOOD_LABELS[index]}`}
            onClick={() => moodMinStore.set(index + 1)}
          />
        ))}
      </div>
      <span className="e" aria-hidden>{MOOD_EMOJI[9]}</span>
      <button type="button" className={`chip${min >= GOOD_NEWS_MIN ? ' on' : ''}`} onClick={() => moodMinStore.set(min >= GOOD_NEWS_MIN ? 1 : GOOD_NEWS_MIN)}>
        ☀️ Good news only
      </button>
      {min > 1 && <span className="hint">Showing mood {min}+ </span>}
    </div>
  )
}
