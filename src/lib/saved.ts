import { createStore } from './store'
import type { Article } from '../types'

export const DEFAULT_COLLECTION = 'Read later'

export interface SavedItem {
  article: Article
  collection: string
  savedAt: string
}

const isSaved = (v: unknown): v is SavedItem[] =>
  Array.isArray(v) && v.every((i) => i && typeof i === 'object' && 'article' in i && 'collection' in i && typeof i.collection === 'string')

export const savedStore = createStore<SavedItem[]>('newsflash.saved', [], isSaved)

export const isStorySaved = (items: SavedItem[], id: string) => items.some((i) => i.article.id === id)

export function toggleSaved(article: Article) {
  const items = savedStore.get()
  savedStore.set(isStorySaved(items, article.id) ? items.filter((i) => i.article.id !== article.id) : [{ article, collection: DEFAULT_COLLECTION, savedAt: new Date().toISOString() }, ...items])
}

export function moveSaved(id: string, collection: string) {
  const name = collection.trim().slice(0, 30) || DEFAULT_COLLECTION
  savedStore.set(savedStore.get().map((i) => (i.article.id === id ? { ...i, collection: name } : i)))
}

export function collectionsOf(items: SavedItem[]): string[] {
  return [DEFAULT_COLLECTION, ...new Set(items.map((i) => i.collection).filter((c) => c !== DEFAULT_COLLECTION))]
}

const csvCell = (value: string | number) => {
  let text = String(value)
  if (/^[=+\-@\t\r]/.test(text)) text = `'${text}` // stop spreadsheets from running a headline as a formula
  return `"${text.replace(/"/g, '""')}"`
}

export function toCsv(items: SavedItem[]): string {
  const rows = items.map((i) => [i.article.title, i.article.source, i.article.category, i.article.mood.score, i.article.publishedAt, i.collection, i.article.url].map(csvCell).join(','))
  return ['Title,Source,Topic,Mood (1-10),Published,Collection,Link', ...rows].join('\n')
}

export function downloadCsv(items: SavedItem[]) {
  const url = URL.createObjectURL(new Blob([toCsv(items)], { type: 'text/csv;charset=utf-8' }))
  const link = Object.assign(document.createElement('a'), { href: url, download: 'newsflash-saved.csv' })
  link.click()
  URL.revokeObjectURL(url)
}
