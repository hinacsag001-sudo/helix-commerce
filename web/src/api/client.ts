export type UserProfile = {
  id: number
  full_name: string
  email: string
  role: 'admin' | 'owner' | 'staff' | string
  is_active: boolean
  business_id: number | null
  business_name: string | null
  business_slug: string | null
  business_status: string | null
}

export type AuthLoginResponse = {
  access_token: string
  token_type: string
  role: string
  redirect_to: string
  user: UserProfile
}

export type StoreSummary = {
  id: number
  name: string
  slug: string | null
  industry: string | null
  description: string | null
  currency: string | null
}

export type StorefrontProduct = {
  id: number
  name: string
  description: string | null
  price: number
  category: string | null
  in_stock: boolean
  stock_quantity?: number
}

export type StorefrontData = {
  business: {
    id: number
    name: string
    slug: string | null
    industry: string | null
    description: string | null
    currency: string | null
    website: string | null
    tone: string | null
  }
  total_products: number
  products: StorefrontProduct[]
}

export type ChatSource = {
  document_id: number
  title: string
}

export type ChatResponse = {
  store_name: string
  store_slug: string | null
  query: string
  response: {
    status?: string
    answer?: string
    message?: string
    agent?: string
    business_name?: string
    generation_mode?: string
    requires_verification?: boolean
    missing?: string[]
    order_number_hint?: string
    order?: {
      order_number: string
      status: string
      total_amount?: number
    }
    products?: StorefrontProduct[]
    sources?: ChatSource[]
  }
}

export type ProductRecord = {
  id: number
  name: string
  description: string | null
  price: number
  stock_quantity: number
  category: string | null
  business_id: number
}

export type KnowledgeRecord = {
  id: number
  title: string
  content: string
  category: string
  business_id: number
}

export type OrderRecord = {
  id: number
  order_number: string
  customer_name: string
  status: string
  total_amount: number
  business_id: number
}

export type AdminBusiness = {
  id: number
  name: string
  slug: string | null
  industry: string
  description: string | null
  currency: string
  timezone: string
  website: string | null
  tone: string
  status: 'active' | 'suspended' | string
  counts: {
    products: number
    knowledge_articles: number
    orders: number
    users: number
  }
}

const TOKEN_KEY = 'helix_access_token'
const USER_KEY = 'helix_user'

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function getStoredUser(): UserProfile | null {
  const raw = localStorage.getItem(USER_KEY)
  if (!raw) return null
  try {
    return JSON.parse(raw) as UserProfile
  } catch {
    return null
  }
}

export function saveSession(token: string, user: UserProfile) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, JSON.stringify(user))
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}

async function request<T>(path: string, init: RequestInit = {}, auth = false): Promise<T> {
  const headers = new Headers(init.headers)
  if (init.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  if (auth) {
    const token = getStoredToken()
    if (!token) throw new Error('Please sign in first.')
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(path, { ...init, headers })
  const text = await response.text()
  const data = text ? JSON.parse(text) : null

  if (!response.ok) {
    const detail = data?.detail || `Request failed (${response.status})`
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return data as T
}

// ---------- Public Storefront ----------
export const listPublicStores = () => request<{ stores: StoreSummary[] }>('/store/')
export const getStorefront = (identifier: string | number) => request<StorefrontData>(`/store/${identifier}`)
export const sendStoreMessage = (
  identifier: string | number,
  query: string,
  customerName?: string,
) =>
  request<ChatResponse>(`/store/${identifier}/chat`, {
    method: 'POST',
    body: JSON.stringify({ query, ...(customerName ? { customer_name: customerName } : {}) }),
  })

// ---------- Auth ----------
export const loginUser = (email: string, password: string) =>
  request<AuthLoginResponse>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })

export const registerBusiness = (payload: {
  full_name: string
  email: string
  password: string
  business_name: string
  industry: string
}) =>
  request<UserProfile>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  })

export const getMe = () => request<UserProfile>('/auth/me', {}, true)

// ---------- Merchant (strictly scoped to own business) ----------
export const getMyBusiness = () =>
  request<Omit<AdminBusiness, 'counts'>>('/businesses/', {}, true)

export const updateMyBusiness = (id: number, payload: Record<string, unknown>) =>
  request(`/businesses/${id}`, { method: 'PUT', body: JSON.stringify(payload) }, true)

export const getProducts = () =>
  request<{ products: ProductRecord[] }>('/products/', {}, true)

export const createProduct = (payload: Record<string, unknown>) =>
  request('/products/', { method: 'POST', body: JSON.stringify(payload) }, true)

export const updateProduct = (id: number, payload: Record<string, unknown>) =>
  request(`/products/${id}`, { method: 'PUT', body: JSON.stringify(payload) }, true)

export const deleteProduct = (id: number) =>
  request(`/products/${id}`, { method: 'DELETE' }, true)

export const getKnowledge = () => request<KnowledgeRecord[]>('/knowledge-base/', {}, true)

export const createKnowledge = (payload: Record<string, unknown>) =>
  request('/knowledge-base/', { method: 'POST', body: JSON.stringify(payload) }, true)

export const updateKnowledge = (id: number, payload: Record<string, unknown>) =>
  request(`/knowledge-base/${id}`, { method: 'PUT', body: JSON.stringify(payload) }, true)

export const deleteKnowledge = (id: number) =>
  request(`/knowledge-base/${id}`, { method: 'DELETE' }, true)

export const getOrders = () => request<{ orders: OrderRecord[] }>('/orders/', {}, true)

export const createOrder = (payload: Record<string, unknown>) =>
  request('/orders/', { method: 'POST', body: JSON.stringify(payload) }, true)

export const updateOrder = (id: number, payload: Record<string, unknown>) =>
  request(`/orders/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }, true)

export const deleteOrder = (id: number) =>
  request(`/orders/${id}`, { method: 'DELETE' }, true)

export const getAgents = () =>
  request<{ business_id: number; agents: Record<string, { enabled: boolean }> }>('/agents/', {}, true)

export const updateAgent = (name: string, enabled: boolean) =>
  request(`/agents/${name}`, { method: 'PATCH', body: JSON.stringify({ enabled }) }, true)

export const askSalesAgent = (customer_query: string) =>
  request<ChatResponse['response']>('/sales/recommendations', {
    method: 'POST',
    body: JSON.stringify({ customer_query }),
  }, true)

export const askServiceAgent = (customer_query: string, customer_name?: string) =>
  request<{ intent?: string; agent?: string; result?: ChatResponse['response']; status?: string; answer?: string }>(
    '/service/chat',
    {
      method: 'POST',
      body: JSON.stringify({ customer_query, ...(customer_name ? { customer_name } : {}) }),
    },
    true,
  )

// ---------- Platform Admin ----------
export const adminOverview = () =>
  request<{
    total_businesses: number
    active_businesses: number
    suspended_businesses: number
    total_users: number
    total_products: number
    total_knowledge_articles: number
    total_orders: number
  }>('/admin/overview', {}, true)

export const adminListBusinesses = () =>
  request<{ businesses: AdminBusiness[] }>('/admin/businesses', {}, true)

export const adminCreateBusiness = (payload: Record<string, unknown>) =>
  request('/admin/businesses', { method: 'POST', body: JSON.stringify(payload) }, true)

export const adminUpdateBusiness = (id: number, payload: Record<string, unknown>) =>
  request(`/admin/businesses/${id}`, { method: 'PUT', body: JSON.stringify(payload) }, true)

export const adminDeleteBusiness = (id: number) =>
  request(`/admin/businesses/${id}`, { method: 'DELETE' }, true)

export const adminListUsers = () =>
  request<{ users: UserProfile[] }>('/admin/users', {}, true)

export const adminListProducts = (businessId: number) =>
  request<{ products: ProductRecord[] }>(`/admin/businesses/${businessId}/products`, {}, true)

export const adminListKb = (businessId: number) =>
  request<{ articles: KnowledgeRecord[] }>(`/admin/businesses/${businessId}/knowledge-base`, {}, true)

export const adminListOrders = (businessId: number) =>
  request<{ orders: OrderRecord[] }>(`/admin/businesses/${businessId}/orders`, {}, true)

export const adminListAgents = (businessId: number) =>
  request<{ agents: Record<string, { enabled: boolean }> }>(`/admin/businesses/${businessId}/agents`, {}, true)

export const adminUpdateAgent = (businessId: number, name: string, enabled: boolean) =>
  request(`/admin/businesses/${businessId}/agents/${name}`, {
    method: 'PATCH',
    body: JSON.stringify({ enabled }),
  }, true)
