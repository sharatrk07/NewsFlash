import type { Category } from '../types'

export const CATEGORIES: { id: Category; label: string }[] = [
  { id: 'general', label: 'Top' },
  { id: 'business', label: 'Business' },
  { id: 'technology', label: 'Tech' },
  { id: 'sports', label: 'Sports' },
  { id: 'science', label: 'Science' },
  { id: 'health', label: 'Health' },
  { id: 'entertainment', label: 'Entertainment' },
]

export const categoryLabel = (id: string) => CATEGORIES.find((c) => c.id === id)?.label ?? id
export const isCategory = (id: string | undefined): id is Category => CATEGORIES.some((c) => c.id === id)
