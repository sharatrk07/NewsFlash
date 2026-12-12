import { describe, expect, it } from 'vitest'
import { averageMood, GOOD_NEWS_MIN, MOOD_COLORS, MOOD_EMOJI, MOOD_LABELS, moodColor } from './mood'

describe('mood helpers', () => {
  it('has a colour, emoji and label for each of the 10 levels', () => {
    expect([MOOD_COLORS.length, MOOD_EMOJI.length, MOOD_LABELS.length]).toEqual([10, 10, 10])
  })
  it('keeps colours inside the scale', () => {
    expect(moodColor(0)).toBe(MOOD_COLORS[0])
    expect(moodColor(99)).toBe(MOOD_COLORS[9])
  })
  it('averages moods and rounds to a whole score', () => {
    const mood = (score: number) => ({ score, emoji: '', label: '' })
    expect(averageMood([mood(2), mood(3), mood(4)])).toMatchObject({ score: 3, label: 'Gloomy' })
    expect(averageMood([])).toMatchObject({ score: 5, label: 'Just the facts' })
  })
  it('treats 6 and above as good news', () => {
    expect(GOOD_NEWS_MIN).toBe(6)
  })
})
