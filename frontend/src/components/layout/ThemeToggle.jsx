import { Moon } from 'lucide-react'
import useTheme from '../../hooks/useTheme.js'

function ThemeToggle() {
  const [theme, setTheme] = useTheme()
  const isDark = theme === 'dark'

  return (
    <button
      type="button"
      className="sidebar-link sidebar-theme-toggle"
      aria-pressed={isDark}
      onClick={() => setTheme(isDark ? 'light' : 'dark')}
    >
      <Moon size={18} aria-hidden="true" />
      <span>Dark mode</span>
      <span className="sidebar-switch" aria-hidden="true" />
    </button>
  )
}

export default ThemeToggle
