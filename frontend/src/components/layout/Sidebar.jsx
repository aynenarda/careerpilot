import { NavLink } from 'react-router-dom'
import {
  ChartColumn,
  History,
  LayoutDashboard,
  Mic,
  Route as RouteIcon,
  ShieldCheck,
  Target,
  UserRound,
} from 'lucide-react'
import './Sidebar.css'

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/profile', label: 'Profile', icon: UserRound },
  { to: '/skills', label: 'Skill gaps', icon: Target },
  { to: '/interview', label: 'Interview', icon: Mic },
  { to: '/report', label: 'Report', icon: ChartColumn },
  { to: '/roadmap', label: 'Roadmap', icon: RouteIcon },
  { to: '/history', label: 'History', icon: History },
]

function linkClass({ isActive }) {
  return isActive ? 'sidebar-link is-active' : 'sidebar-link'
}

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <img src="/favicon.svg" alt="" width="28" height="28" />
        <span>CareerPilot</span>
      </div>

      <nav className="sidebar-nav" aria-label="Main">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} className={linkClass}>
            <Icon size={18} aria-hidden="true" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <NavLink to="/privacy" className={linkClass}>
          <ShieldCheck size={18} aria-hidden="true" />
          <span>Privacy</span>
        </NavLink>
        <p className="sidebar-note">Demo mode · sample data</p>
      </div>
    </aside>
  )
}

export default Sidebar
