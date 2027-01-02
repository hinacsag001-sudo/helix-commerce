import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import {
  clearSession,
  getMe,
  getStoredToken,
  getStoredUser,
  loginUser,
  registerBusiness,
  saveSession,
  type UserProfile,
} from '../api/client'

type AuthContextValue = {
  user: UserProfile | null
  token: string | null
  loading: boolean
  login: (email: string, password: string) => Promise<UserProfile>
  register: (payload: {
    full_name: string
    email: string
    password: string
    business_name: string
    industry: string
  }) => Promise<UserProfile>
  logout: () => void
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => getStoredToken())
  const [user, setUser] = useState<UserProfile | null>(() => getStoredUser())
  const [loading, setLoading] = useState<boolean>(Boolean(getStoredToken()))

  useEffect(() => {
    if (!token) {
      setLoading(false)
      return
    }
    getMe()
      .then((profile) => {
        setUser(profile)
        saveSession(token, profile)
      })
      .catch(() => {
        clearSession()
        setToken(null)
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [token])

  async function login(email: string, password: string): Promise<UserProfile> {
    const data = await loginUser(email, password)
    saveSession(data.access_token, data.user)
    setToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  async function register(payload: {
    full_name: string
    email: string
    password: string
    business_name: string
    industry: string
  }): Promise<UserProfile> {
    await registerBusiness(payload)
    return login(payload.email, payload.password)
  }

  async function refreshUser() {
    if (!token) return
    const profile = await getMe()
    setUser(profile)
    saveSession(token, profile)
  }

  function logout() {
    clearSession()
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
