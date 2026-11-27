import { Route as RouteIcon } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function RoadmapPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 4 · Guidance"
        title="Roadmap"
        description="Steps to close the skill gaps found in your profile and interviews."
      />
      <EmptyState
        icon={RouteIcon}
        title="No roadmap yet"
        description="Your roadmap is built from the gaps found in your profile and your interview report."
      />
    </>
  )
}

export default RoadmapPage
