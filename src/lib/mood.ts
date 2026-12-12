import type { Mood } from '../types'

/** One colour per mood score, from red (1) through grey (5) to cyan (10). */
export const MOOD_COLORS = ['#ef4444', '#f2603f', '#f97316', '#f59e0b', '#9aa4b5', '#a3d65c', '#4ade80', '#34d399', '#2dd4bf', '#22d3ee']

export const MOOD_LABELS = ['Heartbreaking', 'Very sad', 'Gloomy', 'Tense', 'Just the facts', 'Pleasant', 'Good news', 'Great news', 'Feel-good', 'Pure joy']
export const MOOD_EMOJI = ['😭', '😢', '😟', '😕', '😐', '🙂', '😊', '😄', '😁', '🤩']

export const GOOD_NEWS_MIN = 6

export const moodColor = (score: number) => MOOD_COLORS[Math.min(10, Math.max(1, score)) - 1]

/** Average mood of a list of stories, as a Mood. */
export function averageMood(moods: Mood[]): Mood {
  if (!moods.length) return { score: 5, emoji: MOOD_EMOJI[4], label: MOOD_LABELS[4] }
  const score = Math.round(moods.reduce((sum, m) => sum + m.score, 0) / moods.length)
  return { score, emoji: MOOD_EMOJI[score - 1], label: MOOD_LABELS[score - 1] }
}
