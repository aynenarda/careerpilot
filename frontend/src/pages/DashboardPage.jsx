import { LayoutDashboard } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function DashboardPage() {
  return (
    <>
      <PageHeader
        eyebrow="Overview"
        title="Dashboard"
        description="Your progress across profile, skill gaps, interviews and reports."
      />
      <EmptyState
        icon={LayoutDashboard}
        title="Nothing to show yet"
        description="Once you add a profile and finish an interview, your progress and next steps will be shown here."
      />
    </>
  )
}

export default DashboardPage
