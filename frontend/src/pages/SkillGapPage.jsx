import { Target } from 'lucide-react'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function SkillGapPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 1 · Skill gaps"
        title="Skill gaps"
        description="Compare your profile with the requirements of a target role."
      />
      <EmptyState
        icon={Target}
        title="No target role yet"
        description="Pick a target role to see which skills you match and which ones are weak or missing."
      />
    </>
  )
}

export default SkillGapPage
