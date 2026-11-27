import { ChartColumn } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function ReportPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 3 · Assessment"
        title="Report"
        description="Your scores and the measurements each one comes from."
      />
      <EmptyState
        icon={ChartColumn}
        title="No report yet"
        description="Finish an interview to see your scores and the evidence behind each one."
      />
    </>
  )
}

export default ReportPage
