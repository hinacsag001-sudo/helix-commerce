import { useState } from 'react'
import type { FormEvent } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import {
  Building2,
  ExternalLink,
  LayoutDashboard,
  LogOut,
  Shield,
  Sparkles,
  Trash2,
  Users,
  Wrench,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import {
  adminCreateBusiness,
  adminDeleteBusiness,
  adminListAgents,
  adminListBusinesses,
  adminListKb,
  adminListOrders,
  adminListProducts,
  adminListUsers,
  adminOverview,
  adminUpdateAgent,
  adminUpdateBusiness,
  type AdminBusiness,
} from '../api/client'
import { useAuth } from '../context/AuthContext'
import '../Dashboard.css'

type Tab = 'overview' | 'businesses' | 'inspector' | 'users'

export default function AdminDashboardPage() {
  const { user, logout } = useAuth()
  const qc = useQueryClient()
  const [tab, setTab] = useState<Tab>('overview')
  const [statusMsg, setStatusMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')

  // Create business form
  const [name, setName] = useState('')
  const [industry, setIndustry] = useState('')
  const [currency, setCurrency] = useState('PKR')
  const [tone, setTone] = useState('friendly and professional')
  const [description, setDescription] = useState('')
  const [ownerName, setOwnerName] = useState('')
  const [ownerEmail, setOwnerEmail] = useState('')
  const [ownerPassword, setOwnerPassword] = useState('')

  // Inspector selected business (ADMIN ONLY)
  const [inspectId, setInspectId] = useState<number | null>(null)

  const overviewQ = useQuery({ queryKey: ['admin-overview'], queryFn: adminOverview })
  const businessesQ = useQuery({ queryKey: ['admin-businesses'], queryFn: adminListBusinesses })
  const usersQ = useQuery({ queryKey: ['admin-users'], queryFn: adminListUsers, enabled: tab === 'users' })

  const businesses = businessesQ.data?.businesses || []
  const activeInspectId = inspectId ?? businesses[0]?.id ?? null

  const insProductsQ = useQuery({
    queryKey: ['admin-products', activeInspectId],
    queryFn: () => adminListProducts(activeInspectId!),
    enabled: tab === 'inspector' && activeInspectId !== null,
  })
  const insKbQ = useQuery({
    queryKey: ['admin-kb', activeInspectId],
    queryFn: () => adminListKb(activeInspectId!),
    enabled: tab === 'inspector' && activeInspectId !== null,
  })
  const insOrdersQ = useQuery({
    queryKey: ['admin-orders', activeInspectId],
    queryFn: () => adminListOrders(activeInspectId!),
    enabled: tab === 'inspector' && activeInspectId !== null,
  })
  const insAgentsQ = useQuery({
    queryKey: ['admin-agents', activeInspectId],
    queryFn: () => adminListAgents(activeInspectId!),
    enabled: tab === 'inspector' && activeInspectId !== null,
  })

  async function handleCreateBusiness(e: FormEvent) {
    e.preventDefault()
    setErrorMsg('')
    setStatusMsg('')
    try {
      await adminCreateBusiness({
        name: name.trim(),
        industry: industry.trim(),
        currency: currency.trim() || 'PKR',
        tone: tone.trim() || 'friendly and professional',
        description: description.trim() || null,
        status: 'active',
        ...(ownerEmail.trim()
          ? {
              owner_full_name: ownerName.trim(),
              owner_email: ownerEmail.trim(),
              owner_password: ownerPassword,
            }
          : {}),
      })
      setName('')
      setIndustry('')
      setDescription('')
      setOwnerName('')
      setOwnerEmail('')
      setOwnerPassword('')
      setStatusMsg('Business created successfully.')
      qc.invalidateQueries({ queryKey: ['admin-businesses'] })
      qc.invalidateQueries({ queryKey: ['admin-overview'] })
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to create business.')
    }
  }

  async function toggleStatus(b: AdminBusiness) {
    setErrorMsg('')
    try {
      await adminUpdateBusiness(b.id, {
        name: b.name,
        industry: b.industry,
        description: b.description,
        currency: b.currency,
        timezone: b.timezone,
        website: b.website,
        tone: b.tone,
        status: b.status === 'active' ? 'suspended' : 'active',
      })
      qc.invalidateQueries({ queryKey: ['admin-businesses'] })
      qc.invalidateQueries({ queryKey: ['admin-overview'] })
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to update status.')
    }
  }

  async function handleDelete(b: AdminBusiness) {
    if (!window.confirm(`Delete "${b.name}" and ALL its products, KB docs, orders, and users?`)) return
    setErrorMsg('')
    try {
      await adminDeleteBusiness(b.id)
      qc.invalidateQueries({ queryKey: ['admin-businesses'] })
      qc.invalidateQueries({ queryKey: ['admin-overview'] })
      setStatusMsg(`Deleted ${b.name}.`)
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to delete business.')
    }
  }

  async function handleToggleAgent(agentName: string, enabled: boolean) {
    if (!activeInspectId) return
    try {
      await adminUpdateAgent(activeInspectId, agentName, enabled)
      qc.invalidateQueries({ queryKey: ['admin-agents', activeInspectId] })
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Failed to update agent.')
    }
  }

  return (
    <div className="dash-shell">
      <aside className="dash-sidebar">
        <div className="dash-logo">
          <span className="brand-mark"><Sparkles size={16} /></span>
          <span>HelixCommerce</span>
        </div>
        <div className="dash-role-badge admin">
          <Shield size={13} />
          <div>
            <strong>PLATFORM ADMIN</strong>
            <small>{user?.email}</small>
          </div>
        </div>

        <nav className="dash-nav">
          <button className={tab === 'overview' ? 'active' : ''} onClick={() => setTab('overview')}>
            <LayoutDashboard size={16} /> Platform Overview
          </button>
          <button className={tab === 'businesses' ? 'active' : ''} onClick={() => setTab('businesses')}>
            <Building2 size={16} /> Businesses
          </button>
          <button className={tab === 'inspector' ? 'active' : ''} onClick={() => setTab('inspector')}>
            <Wrench size={16} /> Manage Store Data
          </button>
          <button className={tab === 'users' ? 'active' : ''} onClick={() => setTab('users')}>
            <Users size={16} /> Users
          </button>
        </nav>

        <div className="dash-sidebar-footer">
          <Link to="/" className="dash-ghost-btn"><ExternalLink size={15} /> Storefront Directory</Link>
          <button className="dash-logout-btn" onClick={logout}><LogOut size={15} /> Sign Out</button>
        </div>
      </aside>

      <main className="dash-main">
        {statusMsg && <div className="success-banner">{statusMsg}</div>}
        {errorMsg && <div className="error-banner">{errorMsg}</div>}

        {tab === 'overview' && (
          <section>
            <header className="dash-header">
              <h1>Platform Overview</h1>
              <p>Only the platform administrator can view and manage all businesses.</p>
            </header>
            <div className="kpi-grid">
              <div className="kpi-card"><span>Total Businesses</span><strong>{overviewQ.data?.total_businesses ?? 0}</strong></div>
              <div className="kpi-card"><span>Active Stores</span><strong>{overviewQ.data?.active_businesses ?? 0}</strong></div>
              <div className="kpi-card"><span>Suspended</span><strong>{overviewQ.data?.suspended_businesses ?? 0}</strong></div>
              <div className="kpi-card"><span>Users</span><strong>{overviewQ.data?.total_users ?? 0}</strong></div>
              <div className="kpi-card"><span>Products</span><strong>{overviewQ.data?.total_products ?? 0}</strong></div>
              <div className="kpi-card"><span>Orders</span><strong>{overviewQ.data?.total_orders ?? 0}</strong></div>
            </div>
          </section>
        )}

        {tab === 'businesses' && (
          <section>
            <header className="dash-header">
              <h1>Businesses</h1>
              <p>Create, suspend/reactivate, or remove businesses across HelixCommerce.</p>
            </header>

            <div className="panel">
              <h3>All Registered Stores</h3>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Name</th><th>Slug</th><th>Industry</th><th>Status</th><th>Products</th><th>Orders</th><th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {businesses.map((b) => (
                      <tr key={b.id}>
                        <td><strong>{b.name}</strong></td>
                        <td><Link to={`/${b.slug || b.id}`}>/shop/{b.slug || b.id}</Link></td>
                        <td>{b.industry}</td>
                        <td><span className={`pill ${b.status}`}>{b.status}</span></td>
                        <td>{b.counts.products}</td>
                        <td>{b.counts.orders}</td>
                        <td className="row-actions">
                          <button className="btn-sm" onClick={() => toggleStatus(b)}>
                            {b.status === 'active' ? 'Suspend' : 'Activate'}
                          </button>
                          <button className="btn-sm danger" onClick={() => handleDelete(b)}>
                            <Trash2 size={14} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <form className="panel form-grid" onSubmit={handleCreateBusiness}>
              <h3>Create Business &amp; Owner Account</h3>
              <label>Business Name *<input required value={name} onChange={(e) => setName(e.target.value)} /></label>
              <label>Industry *<input required value={industry} onChange={(e) => setIndustry(e.target.value)} /></label>
              <label>Currency<input value={currency} onChange={(e) => setCurrency(e.target.value)} /></label>
              <label>AI Assistant Tone<input value={tone} onChange={(e) => setTone(e.target.value)} /></label>
              <label className="span-2">Description<input value={description} onChange={(e) => setDescription(e.target.value)} /></label>
              <label>Owner Name (optional)<input value={ownerName} onChange={(e) => setOwnerName(e.target.value)} /></label>
              <label>Owner Email (optional)<input type="email" value={ownerEmail} onChange={(e) => setOwnerEmail(e.target.value)} /></label>
              <label className="span-2">Owner Password (min 8 chars, required if email set)<input type="password" minLength={8} value={ownerPassword} onChange={(e) => setOwnerPassword(e.target.value)} /></label>
              <div className="span-2">
                <button type="submit" className="btn-primary">Create Business</button>
              </div>
            </form>
          </section>
        )}

        {tab === 'inspector' && (
          <section>
            <header className="dash-header">
              <h1>Manage Store Data (Admin Only)</h1>
              <p>This selector exists exclusively in the Platform Admin workspace.</p>
            </header>
            <div className="panel">
              <label className="inline-select">
                Selected Business:
                <select
                  value={activeInspectId ?? ''}
                  onChange={(e) => setInspectId(Number(e.target.value))}
                >
                  {businesses.map((b) => (
                    <option key={b.id} value={b.id}>{b.name} ({b.status})</option>
                  ))}
                </select>
              </label>

              <div className="agent-toggles">
                {['sales', 'support'].map((agent) => {
                  const enabled = Boolean(insAgentsQ.data?.agents?.[agent]?.enabled ?? true)
                  return (
                    <label key={agent} className="toggle-card">
                      <input
                        type="checkbox"
                        checked={enabled}
                        onChange={(e) => handleToggleAgent(agent, e.target.checked)}
                      />
                      <span><strong>{agent.toUpperCase()} Agent</strong> ({enabled ? 'Enabled' : 'Disabled'})</span>
                    </label>
                  )
                })}
              </div>
            </div>

            <div className="two-col">
              <div className="panel">
                <h3>Products ({insProductsQ.data?.products.length ?? 0})</h3>
                <ul className="simple-list">
                  {(insProductsQ.data?.products || []).map((p) => (
                    <li key={p.id}><strong>{p.name}</strong><span>{p.price} • Stock: {p.stock_quantity}</span></li>
                  ))}
                </ul>
              </div>
              <div className="panel">
                <h3>Knowledge Base ({insKbQ.data?.articles.length ?? 0})</h3>
                <ul className="simple-list">
                  {(insKbQ.data?.articles || []).map((d) => (
                    <li key={d.id}><strong>{d.title}</strong><span>{d.category}</span></li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="panel">
              <h3>Orders ({insOrdersQ.data?.orders.length ?? 0})</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Order #</th><th>Customer</th><th>Status</th><th>Total</th></tr></thead>
                  <tbody>
                    {(insOrdersQ.data?.orders || []).map((o) => (
                      <tr key={o.id}>
                        <td>{o.order_number}</td><td>{o.customer_name}</td><td>{o.status}</td><td>{o.total_amount}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}

        {tab === 'users' && (
          <section>
            <header className="dash-header">
              <h1>Platform Users</h1>
              <p>All admin, owner, and staff accounts.</p>
            </header>
            <div className="panel table-wrap">
              <table>
                <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Business</th></tr></thead>
                <tbody>
                  {(usersQ.data?.users || []).map((u) => (
                    <tr key={u.id}>
                      <td>{u.id}</td>
                      <td>{u.full_name}</td>
                      <td>{u.email}</td>
                      <td><span className={`pill ${u.role}`}>{u.role}</span></td>
                      <td>{u.business_name || 'Platform (All)'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}
      </main>
    </div>
  )
}
