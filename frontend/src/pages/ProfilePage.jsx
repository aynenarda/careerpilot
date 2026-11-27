import { UserRound } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function ProfilePage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 1 · Profile"
        title="Profile"
        description="Build your profile by entering your details or uploading your CV."
      />
      <EmptyState
        icon={UserRound}
        title="No profile yet"
        description="Enter your details step by step, or upload a CV and check what was extracted from it."
      />
    </>
  )
}

export default ProfilePage
