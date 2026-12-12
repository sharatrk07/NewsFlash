import { beforeEach, describe, expect, it } from 'vitest'
import { collectionsOf, DEFAULT_COLLECTION, isStorySaved, moveSaved, savedStore, toCsv, toggleSaved } from './saved'
import type { Article } from '../types'

const story = (id: string, title = `Story ${id}`): Article => ({
  id, title, url: `https://example.com/${id}`, source: 'The Hindu', publishedAt: '2026-12-12T08:00:00Z', description: '', image: '',
  category: 'general', readMinutes: null, mood: { score: 6, emoji: '🙂', label: 'Pleasant' },
})

beforeEach(() => savedStore.set([]))

describe('saved stories', () => {
  it('saves and removes a story with one toggle', () => {
    toggleSaved(story('a'))
    expect(isStorySaved(savedStore.get(), 'a')).toBe(true)
    toggleSaved(story('a'))
    expect(savedStore.get()).toEqual([])
  })
  it('puts new stories in Read later, newest first', () => {
    toggleSaved(story('a')); toggleSaved(story('b'))
    expect(savedStore.get().map((i) => i.article.id)).toEqual(['b', 'a'])
    expect(savedStore.get()[0].collection).toBe(DEFAULT_COLLECTION)
  })
  it('moves a story to a named collection and lists the collections', () => {
    toggleSaved(story('a')); moveSaved('a', '  Cricket  ')
    expect(savedStore.get()[0].collection).toBe('Cricket')
    expect(collectionsOf(savedStore.get())).toEqual([DEFAULT_COLLECTION, 'Cricket'])
  })
  it('remembers stories in localStorage', () => {
    toggleSaved(story('a'))
    expect(JSON.parse(localStorage.getItem('newsflash.saved') ?? '[]')).toHaveLength(1)
  })
  it('exports a CSV that escapes quotes and blocks spreadsheet formulas', () => {
    toggleSaved(story('a', 'He said "wow", then left'))
    toggleSaved(story('b', '=HYPERLINK("http://evil")'))
    const csv = toCsv(savedStore.get())
    expect(csv.split('\n')[0]).toBe('Title,Source,Topic,Mood (1-10),Published,Collection,Link')
    expect(csv).toContain('"He said ""wow"", then left"')
    expect(csv).toContain(`"'=HYPERLINK(""http://evil"")"`)
  })
})
