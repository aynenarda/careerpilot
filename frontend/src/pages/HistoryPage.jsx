import { History } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function HistoryPage() {
  return (
    <>
      <PageHeader eyebrow="Progress" title="History" description="Compare your interview sessions over time." />
      <EmptyState
        icon={History}
        title="No sessions yet"
        description="Finished interviews will be listed here so you can compare them."
      />
    </>
  )
}

export default HistoryPage
