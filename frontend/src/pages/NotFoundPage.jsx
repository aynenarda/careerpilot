import { Link } from 'react-router-dom'
import PageHeader from '../components/PageHeader.jsx'

function NotFoundPage() {
  return (
    <>
      <PageHeader title="Page not found" description="The page you're looking for doesn't exist." />
      <Link to="/">Back to dashboard</Link>
    </>
  )
}

export default NotFoundPage
