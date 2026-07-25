import { Routes, Route, Navigate } from 'react-router-dom'
import { useContext } from 'react'
import { AuthContext } from './context/AuthContext'
import Navbar from './components/Navbar'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Clients from './pages/Clients'
import ClientDetail from './pages/ClientDetail'
import CreditRequests from './pages/CreditRequests'
import CreditRequestDetail from './pages/CreditRequestDetail'
import NewCreditRequest from './pages/NewCreditRequest'
import Notifications from './pages/Notifications'

const ProtectedRoute = ({ children, roles }) => {
  const { user, loading } = useContext(AuthContext)
  
  if (loading) return <div>Chargement...</div>
  if (!user) return <Navigate to="/login" />
  if (roles && !roles.includes(user.role)) return <Navigate to="/dashboard" />
  
  return children
}

function App() {
  return (
    <div className="min-vh-100 bg-light">
      <Navbar />
      <div className="container mt-4">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Navigate to="/dashboard" />} />
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          } />
          <Route path="/clients" element={
            <ProtectedRoute>
              <Clients />
            </ProtectedRoute>
          } />
          <Route path="/clients/:id" element={
            <ProtectedRoute>
              <ClientDetail />
            </ProtectedRoute>
          } />
          <Route path="/credit-requests" element={
            <ProtectedRoute>
              <CreditRequests />
            </ProtectedRoute>
          } />
          <Route path="/credit-requests/new" element={
            <ProtectedRoute roles={['ADVISOR', 'ADMIN']}>
              <NewCreditRequest />
            </ProtectedRoute>
          } />
          <Route path="/credit-requests/:id" element={
            <ProtectedRoute>
              <CreditRequestDetail />
            </ProtectedRoute>
          } />
          <Route path="/notifications" element={
            <ProtectedRoute>
              <Notifications />
            </ProtectedRoute>
          } />
        </Routes>
      </div>
    </div>
  )
}

export default App
