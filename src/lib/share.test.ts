import { describe, expect, it } from 'vitest'
import { SHARE_TARGETS } from './share'
import type { Article } from '../types'

const article = { title: 'Rain & floods: "worst" in years', url: 'https://example.com/a?x=1&y=2', source: 'The Hindu' } as Article

describe('share links', () => {
  it('encodes the title and link so special characters survive', () => {
    for (const target of SHARE_TARGETS) {
      const href = target.href(article)
      expect(href).not.toContain(' ')
      expect(href).toContain(encodeURIComponent(article.url).slice(0, 25))
    }
  })
  it('offers WhatsApp, X, Telegram and email', () => {
    expect(SHARE_TARGETS.map((t) => t.id)).toEqual(['whatsapp', 'x', 'telegram', 'email'])
  })
})
