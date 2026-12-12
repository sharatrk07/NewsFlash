import type { CSSProperties } from 'react'
import { moodColor } from '../lib/mood'
import type { Mood } from '../types'

export function MoodChip({ mood, large = false }: { mood: Mood; large?: boolean }) {
  return (
    <span className={`mood${large ? ' big' : ''}`} style={{ '--c': moodColor(mood.score) } as CSSProperties} title={`Estimated mood ${mood.score}/10`}>
      <b>{mood.emoji}</b>
      {mood.score}/10{large && <i>{mood.label}</i>}
    </span>
  )
}
