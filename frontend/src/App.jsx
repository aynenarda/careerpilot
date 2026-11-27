import { Route, Routes } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout.jsx'
import CvAnalysisPage from './pages/CvAnalysisPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import InterviewPage from './pages/InterviewPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import PrivacyPage from './pages/PrivacyPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import ReportPage from './pages/ReportPage.jsx'
import RoadmapPage from './pages/RoadmapPage.jsx'
import SkillGapPage from './pages/SkillGapPage.jsx'

function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="cv" element={<CvAnalysisPage />} />
        <Route path="profile" element={<ProfilePage />} />
        <Route path="skills" element={<SkillGapPage />} />
        <Route path="interview" element={<InterviewPage />} />
        <Route path="report" element={<ReportPage />} />
        <Route path="roadmap" element={<RoadmapPage />} />
        <Route path="history" element={<HistoryPage />} />
        <Route path="privacy" element={<PrivacyPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}

export default App
