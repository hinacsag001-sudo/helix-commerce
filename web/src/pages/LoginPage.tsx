import { useState } from 'react'
import type { FormEvent } from 'react'
import { ArrowLeft, Lock, Sparkles } from 'lucide-react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import '../Dashboard.css'

export default function LoginPage() {
  const { user, login, register } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [fullName, setFullName] = useState('')
  const [businessName, setBusinessName] = useState('')
  const [industry, setIndustry] = useState('')

  if (user) {
    return <Navigate to={user.role === 'admin' ? '/admin' : '/dashboard'} replace />
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      const loggedIn =
        mode === 'login'
          ? await login(email.trim(), password)
          : await register({
              full_name: fullName.trim(),
              email: email.trim(),
              password,
              business_name: businessName.trim(),
              industry: industry.trim(),
            })
      navigate(loggedIn.role === 'admin' ? '/admin' : '/dashboard', { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <Link className="auth-back" to="/"><ArrowLeft size={15} /> Back to stores</Link>
        <div className="auth-brand">
          <span className="brand-mark"><Sparkles size={18} /></span>
          <div>
            <h1>HelixCommerce</h1>
            <p>Role-based sign in for Platform Admin &amp; Businesses</p>
          </div>
        </div>

        <div className="segmented">
          <button
            type="button"
            className={mode === 'login' ? 'active' : ''}
            onClick={() => { setMode('login'); setError('') }}
          >
            Sign In
          </button>
          <button
            type="button"
            className={mode === 'register' ? 'active' : ''}
            onClick={() => { setMode('register'); setError('') }}
          >
            Register Business
          </button>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          {mode === 'register' && (
            <>
              <label>
                Full Name
                <input required value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Ayesha Khan" />
              </label>
              <label>
                Business Name
                <input required value={businessName} onChange={(e) => setBusinessName(e.target.value)} placeholder="Velvet Studio" />
              </label>
              <label>
                Industry
                <input required value={industry} onChange={(e) => setIndustry(e.target.value)} placeholder="Fashion & Apparel" />
              </label>
            </>
          )}
          <label>
            Email Address
            <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" />
          </label>
          <label>
            Password
            <input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" />
          </label>

          {error && <div className="error-banner">{error}</div>}

          <button type="submit" className="btn-primary" disabled={busy}>
            <Lock size={16} />
            {busy ? 'Authenticating...' : mode === 'login' ? 'Sign In' : 'Create Business Account'}
          </button>
        </form>

        <p className="auth-note">
          Admins are routed to <code>/shop/admin</code>. Business owners are routed to <code>/shop/dashboard</code> locked strictly to their own store.
        </p>
      </div>
    </div>
  )
}
