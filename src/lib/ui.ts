import { useSyncExternalStore } from 'react'
import type { Article } from '../types'

/** Which story's summary drawer is open (not saved between visits). */
let open: Article | null = null
const listeners = new Set<() => void>()
const set = (value: Article | null) => {
  open = value
  listeners.forEach((l) => l())
}

export const drawer = {
  open: (article: Article) => set(article),
  close: () => set(null),
  use: () => useSyncExternalStore((l) => (listeners.add(l), () => listeners.delete(l)), () => open),
}
