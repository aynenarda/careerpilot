import { Compass } from 'lucide-react'
import { Link } from 'react-router-dom'
import EmptyState from '../components/EmptyState.jsx'
import PageHeader from '../components/PageHeader.jsx'

function NotFoundPage() {
  return (
    <>
      <PageHeader eyebrow="Error 404" title="Page not found" />
      <EmptyState icon={Compass} title="This page doesn't exist" description="Check the address or go back to the dashboard.">
        <Link to="/">Back to dashboard</Link>
      </EmptyState>
    </>
  )
}

export default NotFoundPage
