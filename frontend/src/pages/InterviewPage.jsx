import { Mic } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function InterviewPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 2 · Dynamic interview"
        title="Interview"
        description="Practice with a mock interview that adapts to your answers."
      />
      <EmptyState
        icon={Mic}
        title="Interview room"
        description="You'll check your camera and microphone first, then talk with an avatar interviewer."
      />
    </>
  )
}

export default InterviewPage
