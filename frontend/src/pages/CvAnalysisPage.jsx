import { FileText } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function CvAnalysisPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 1 · CV analysis"
        title="CV analysis"
        description="Upload your CV to find your skills and compare them with a target role."
      />
      <EmptyState
        icon={FileText}
        title="No CV uploaded yet"
        description="Your name, contact details and address are masked before analysis. Every extracted item is linked to the line it came from."
      />
    </>
  )
}

export default CvAnalysisPage
