import { Navigate, Route, Routes } from 'react-router-dom'
import LandingPage from './pages/LandingPage'
import DiagnosisPage from './pages/DiagnosisPage'
import ResultPage from './pages/ResultPage'
import LoginPage from './pages/admin/LoginPage'
import AdminLayout from './pages/admin/AdminLayout'
import LeadsPage from './pages/admin/LeadsPage'
import CalendarPage from './pages/admin/CalendarPage'
import AnalyticsPage from './pages/admin/AnalyticsPage'
import MessageQueuePage from './pages/admin/MessageQueuePage'
import InstagramSyncPage from './pages/admin/InstagramSyncPage'
import XPostsPage from './pages/admin/XPostsPage'
import ProtectedRoute from './components/ProtectedRoute'

function MealMaintenance() {
  return (
    <main>
      <h1>食事記録の受付を一時停止しています</h1>
      <p>現在、食事記録の入力・閲覧と写真のアップロードを停止しています。</p>
    </main>
  )
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/diagnosis" element={<DiagnosisPage />} />
      <Route path="/diagnosis/result" element={<ResultPage />} />
      <Route path="/meal" element={<MealMaintenance />} />

      <Route path="/admin/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AdminLayout />}>
          <Route path="/admin" element={<Navigate to="/admin/leads" replace />} />
          <Route path="/admin/leads" element={<LeadsPage />} />
          <Route path="/admin/calendar" element={<CalendarPage />} />
          <Route path="/admin/analytics" element={<AnalyticsPage />} />
          <Route path="/admin/messages" element={<MessageQueuePage />} />
          <Route path="/admin/instagram" element={<InstagramSyncPage />} />
          <Route path="/admin/x-posts" element={<XPostsPage />} />
          <Route path="/admin/meals" element={<MealMaintenance />} />
        </Route>
      </Route>
    </Routes>
  )
}

export default App
