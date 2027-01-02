import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import type { ReactNode } from 'react'
import { AuthProvider, useAuth } from './context/AuthContext'
import AdminDashboardPage from './pages/AdminDashboardPage'
import LoginPage from './pages/LoginPage'
import MerchantDashboardPage from './pages/MerchantDashboardPage'
import StoreDirectoryPage from './pages/StoreDirectoryPage'
import StorefrontPage from './pages/StorefrontPage'

function ProtectedRoute({
  allowedRoles,
  children,
}: {
  allowedRoles: string[]
  children: ReactNode
}) {
  const { user, loading } = useAuth()

  if (loading) {
    return <main className="loading-state">Verifying session...</main>
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (!allowedRoles.includes(user.role)) {
    return <Navigate to={user.role === 'admin' ? '/admin' : '/dashboard'} replace />
  }

  return <>{children}</>
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter basename="/shop">
        <Routes>
          <Route path="/" element={<StoreDirectoryPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <AdminDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute allowedRoles={['owner', 'staff']}>
                <MerchantDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route path="/:storeSlug" element={<StorefrontPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
