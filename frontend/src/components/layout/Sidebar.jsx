import { NavLink } from 'react-router-dom'
import {
  ChartColumn,
  FileText,
  FlaskConical,
  History,
  LayoutDashboard,
  Mic,
  Route as RouteIcon,
  ShieldCheck,
  Target,
  UserRound,
} from 'lucide-react'
import ThemeToggle from './ThemeToggle.jsx'
import './Sidebar.css'

const NAV_GROUPS = [
  {
    id: 'overview',
    items: [{ to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true }],
  },
  {
    id: 'prepare',
    label: 'Prepare',
    items: [
      { to: '/cv', label: 'CV analysis', icon: FileText },
      { to: '/profile', label: 'Profile', icon: UserRound },
      { to: '/skills', label: 'Skill gaps', icon: Target },
    ],
  },
  {
    id: 'practice',
    label: 'Practice',
    items: [{ to: '/interview', label: 'Interview', icon: Mic }],
  },
  {
    id: 'review',
    label: 'Review',
    items: [
      { to: '/report', label: 'Report', icon: ChartColumn },
      { to: '/roadmap', label: 'Roadmap', icon: RouteIcon },
      { to: '/history', label: 'History', icon: History },
    ],
  },
]

function linkClass({ isActive }) {
  return isActive ? 'sidebar-link is-active' : 'sidebar-link'
}

function SidebarLink({ to, label, icon: Icon, end }) {
  return (
    <NavLink to={to} end={end} className={linkClass}>
      <Icon size={18} aria-hidden="true" />
      <span>{label}</span>
    </NavLink>
  )
}

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <img src="/favicon.svg" alt="" width="32" height="32" />
        <span>CareerPilot</span>
      </div>

      <nav className="sidebar-nav" aria-label="Main">
        {NAV_GROUPS.map((group) => (
          <div
            key={group.id}
            className="sidebar-group"
            role="group"
            aria-labelledby={group.label ? `nav-${group.id}` : undefined}
          >
            {group.label && (
              <p id={`nav-${group.id}`} className="sidebar-group-label">
                {group.label}
              </p>
            )}
            {group.items.map((item) => (
              <SidebarLink key={item.to} {...item} />
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="sidebar-group">
          <ThemeToggle />
          <SidebarLink to="/privacy" label="Privacy" icon={ShieldCheck} />
        </div>
        <div className="sidebar-demo">
          <FlaskConical size={16} aria-hidden="true" />
          <div>
            <p className="sidebar-demo-title">Demo mode</p>
            <p className="sidebar-demo-text">Pages use sample data.</p>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
