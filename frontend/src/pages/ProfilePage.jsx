import { UserRound } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function ProfilePage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 1 · Profile"
        title="Profile"
        description="Build your profile step by step, even if you don't have a CV."
      />
      <EmptyState
        icon={UserRound}
        title="No profile yet"
        description="Answer a few guided questions. Your CV is written using only what you enter."
      />
    </>
  )
}

export default ProfilePage
