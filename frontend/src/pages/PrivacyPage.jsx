import { ShieldCheck } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function PrivacyPage() {
  return (
    <>
      <PageHeader
        eyebrow="Data and consent"
        title="Privacy"
        description="Choose what the app may use, and delete your data at any time."
      />
      <EmptyState
        icon={ShieldCheck}
        title="Consent settings"
        description="Camera, microphone and CV permissions will be managed here."
      />
    </>
  )
}

export default PrivacyPage
