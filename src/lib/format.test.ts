import { describe, expect, it } from 'vitest'
import { timeAgo } from './format'

describe('timeAgo', () => {
  const now = Date.parse('2026-12-12T12:00:00Z')
  it('describes recent times in plain words', () => {
    expect(timeAgo('2026-12-12T11:59:40Z', now)).toBe('just now')
    expect(timeAgo('2026-12-12T11:45:00Z', now)).toBe('15 min ago')
    expect(timeAgo('2026-12-12T09:00:00Z', now)).toBe('3 h ago')
    expect(timeAgo('2026-12-11T10:00:00Z', now)).toBe('yesterday')
    expect(timeAgo('2026-12-08T12:00:00Z', now)).toBe('4 days ago')
  })
  it('never shows a negative time for clocks that are slightly ahead', () => {
    expect(timeAgo('2026-12-12T12:05:00Z', now)).toBe('just now')
  })
  it('returns nothing for an unreadable date', () => {
    expect(timeAgo('not a date', now)).toBe('')
  })
})
