import { useCallback, useState } from 'react'

const THEME_STORAGE_KEY = 'careerpilot-theme'

function readTheme() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

function saveTheme(theme) {
  try {
    localStorage.setItem(THEME_STORAGE_KEY, theme)
  } catch {
    return false
  }
  return true
}

function useTheme() {
  const [theme, setThemeState] = useState(readTheme)

  const setTheme = useCallback((next) => {
    document.documentElement.dataset.theme = next
    saveTheme(next)
    setThemeState(next)
  }, [])

  return [theme, setTheme]
}

export default useTheme
