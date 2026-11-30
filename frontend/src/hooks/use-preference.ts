'use client'

import { useEffect, useState } from 'react'
export function usePreference<T extends string>(key: string, initial: T) {
  const [value, setValue] = useState<T>(initial)
  useEffect(() => { const saved = window.localStorage.getItem(key); if (saved) setValue(saved as T) }, [key])
  const update = (next: T) => { setValue(next); window.localStorage.setItem(key, next) }
  return [value, update] as const
}
