import { describe, expect, it, vi } from 'vitest'
import { createStore } from './store'

describe('createStore', () => {
  it('falls back to the default when saved data is broken or the wrong type', () => {
    localStorage.setItem('t.broken', '{nope')
    localStorage.setItem('t.wrong', '"x"')
    const isNumber = (v: unknown): v is number => typeof v === 'number'
    expect(createStore('t.broken', 1, isNumber).get()).toBe(1)
    expect(createStore('t.wrong', 2, isNumber).get()).toBe(2)
  })
  it('keeps working when storage is unavailable', () => {
    const spy = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('full') })
    const store = createStore('t.full', 0, (v): v is number => typeof v === 'number')
    store.set(5)
    expect(store.get()).toBe(5)
    spy.mockRestore()
  })
})
