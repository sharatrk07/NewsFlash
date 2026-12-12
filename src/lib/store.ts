import { useSyncExternalStore } from 'react'

/** A tiny localStorage-backed store that React components can subscribe to. */
export function createStore<T>(key: string, initial: T, valid: (value: unknown) => value is T) {
  const listeners = new Set<() => void>()
  const read = (): T => {
    try {
      const parsed: unknown = JSON.parse(localStorage.getItem(key) ?? 'null')
      return valid(parsed) ? parsed : initial
    } catch {
      return initial
    }
  }
  let snapshot = read()
  const set = (value: T) => {
    snapshot = value
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch {
      /* private mode: keep it in memory only */
    }
    listeners.forEach((l) => l())
  }
  const subscribe = (l: () => void) => {
    listeners.add(l)
    return () => listeners.delete(l)
  }
  const get = () => snapshot
  const use = () => useSyncExternalStore(subscribe, get)
  return { use, get, set }
}
