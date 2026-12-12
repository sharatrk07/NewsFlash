import { createStore } from './store'
import type { Region } from '../types'

export type Theme = 'dark' | 'light'

export const regionStore = createStore<Region>('newsflash.region', 'in', (v): v is Region => v === 'in' || v === 'us')
export const themeStore = createStore<Theme>('newsflash.theme', 'dark', (v): v is Theme => v === 'dark' || v === 'light')
/** Smallest mood a story must have to be shown (1 shows everything). */
export const moodMinStore = createStore<number>('newsflash.moodMin', 1, (v): v is number => typeof v === 'number' && v >= 1 && v <= 10)

export function applyTheme(theme: Theme) {
  document.documentElement.dataset.theme = theme
}
