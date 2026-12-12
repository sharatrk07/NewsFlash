import { useCallback, useEffect, useState } from 'react'
import type { BriefingResponse, Category, HomeResponse, NewsResponse, Region, SummaryResponse } from '../types'

export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(path, { signal })
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    const message = typeof body === 'object' && body && 'error' in body ? String((body as { error: unknown }).error) : 'Something went wrong.'
    throw new Error(message)
  }
  return body as T
}

const qs = (params: Record<string, string>) => new URLSearchParams(params).toString()

export const api = {
  home: (region: Region, signal?: AbortSignal) => getJson<HomeResponse>(`/api/home?${qs({ region })}`, signal),
  news: (region: Region, category: Category, q = '', signal?: AbortSignal) => getJson<NewsResponse>(`/api/news?${qs({ region, category, q })}`, signal),
  briefing: (region: Region, signal?: AbortSignal) => getJson<BriefingResponse>(`/api/briefing?${qs({ region })}`, signal),
  summarize: (url: string, title: string, description: string, signal?: AbortSignal) =>
    getJson<SummaryResponse>(`/api/summarize?${qs({ url, title, description })}`, signal),
}

export interface Loadable<T> {
  data: T | null
  loading: boolean
  error: string | null
  retry: () => void
}

/** Load data when `key` changes, cancelling the previous request. */
export function useLoad<T>(load: (signal: AbortSignal) => Promise<T>, key: string): Loadable<T> {
  const [state, setState] = useState<{ key: string; data: T | null; error: string | null }>({ key: '', data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    load(controller.signal)
      .then((data) => setState({ key, data, error: null }))
      .catch((problem: unknown) => {
        if (controller.signal.aborted) return
        setState({ key, data: null, error: problem instanceof Error ? problem.message : 'Something went wrong.' })
      })
    return () => controller.abort()
    // `load` is recreated on every render; `key` describes what it fetches.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, attempt])

  const retry = useCallback(() => {
    setState({ key: '', data: null, error: null })
    setAttempt((n) => n + 1)
  }, [])

  const current = state.key === key
  return { data: current ? state.data : null, error: current ? state.error : null, loading: !current, retry }
}
