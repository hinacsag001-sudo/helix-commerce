import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import {
  BookOpen,
  Bot,
  ExternalLink,
  LayoutDashboard,
  LogOut,
  Package,
  ShoppingBag,
  Sparkles,
  Store,
  Trash2,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import {
  askSalesAgent,
  askServiceAgent,
  createKnowledge,
  createOrder,
  createProduct,
  deleteKnowledge,
  deleteOrder,
  deleteProduct,
  getAgents,
  getKnowledge,
  getMyBusiness,
  getOrders,
  getProducts,
  updateAgent,
  updateMyBusiness,
  updateOrder,
} from '../api/client'
import { useAuth } from '../context/AuthContext'
import '../Dashboard.css'

type Tab = 'dashboard' | 'profile' | 'products' | 'kb' | 'orders' | 'agents'

export default function MerchantDashboardPage() {
  const { user, logout, refreshUser } = useAuth()
  const qc = useQueryClient()
  const [tab, setTab] = useState<Tab>('dashboard')
  const [msg, setMsg] = useState('')
  const [err, setErr] = useState('')

  const bizQ = useQuery({ queryKey: ['my-business'], queryFn: getMyBusiness })
  const prodsQ = useQuery({ queryKey: ['my-products'], queryFn: getProducts })
  const kbQ = useQuery({ queryKey: ['my-kb'], queryFn: getKnowledge })
  const ordersQ = useQuery({ queryKey: ['my-orders'], queryFn: getOrders })
  const agentsQ = useQuery({
    queryKey: ['my-agents'],
    queryFn: getAgents,
    enabled: user?.role === 'owner' && tab === 'agents',
  })

  // Profile form state
  const [pName, setPName] = useState('')
  const [pIndustry, setPIndustry] = useState('')
  const [pDesc, setPDesc] = useState('')
  const [pCurrency, setPCurrency] = useState('PKR')
  const [pTimezone, setPTimezone] = useState('Asia/Karachi')
  const [pWebsite, setPWebsite] = useState('')
  const [pTone, setPTone] = useState('friendly and professional')

  useEffect(() => {
    if (!bizQ.data) return
    setPName(bizQ.data.name || '')
    setPIndustry(bizQ.data.industry || '')
    setPDesc(bizQ.data.description || '')
    setPCurrency(bizQ.data.currency || 'PKR')
    setPTimezone(bizQ.data.timezone || 'Asia/Karachi')
    setPWebsite(bizQ.data.website || '')
    setPTone(bizQ.data.tone || 'friendly and professional')
  }, [bizQ.data])

  // Product form
  const [prodName, setProdName] = useState('')
  const [prodCat, setProdCat] = useState('')
  const [prodPrice, setProdPrice] = useState('')
  const [prodStock, setProdStock] = useState('10')
  const [prodDesc, setProdDesc] = useState('')

  // KB form
  const [kbTitle, setKbTitle] = useState('')
  const [kbCat, setKbCat] = useState('shipping')
  const [kbContent, setKbContent] = useState('')

  // Order form
  const [ordNum, setOrdNum] = useState('')
  const [ordCust, setOrdCust] = useState('')
  const [ordStatus, setOrdStatus] = useState('processing')
  const [ordTotal, setOrdTotal] = useState('')

  // Agent test state
  const [testQuery, setTestQuery] = useState('')
  const [testName, setTestName] = useState('')
  const [testOut, setTestOut] = useState('')

  const bizSlug = bizQ.data?.slug || String(bizQ.data?.id || '')

  async function saveProfile(e: FormEvent) {
    e.preventDefault()
    if (!bizQ.data) return
    setErr(''); setMsg('')
    try {
      await updateMyBusiness(bizQ.data.id, {
        name: pName.trim(),
        industry: pIndustry.trim(),
        description: pDesc.trim() || null,
        currency: pCurrency.trim() || 'PKR',
        timezone: pTimezone.trim() || 'Asia/Karachi',
        website: pWebsite.trim() || null,
        tone: pTone.trim() || 'friendly and professional',
      })
      await qc.invalidateQueries({ queryKey: ['my-business'] })
      await refreshUser()
      setMsg('Store profile & AI tone updated!')
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to save profile.')
    }
  }

  async function addProduct(e: FormEvent) {
    e.preventDefault()
    setErr(''); setMsg('')
    try {
      await createProduct({
        name: prodName.trim(),
        category: prodCat.trim() || null,
        price: Number(prodPrice),
        stock_quantity: Number(prodStock),
        description: prodDesc.trim() || null,
      })
      setProdName(''); setProdCat(''); setProdPrice(''); setProdStock('10'); setProdDesc('')
      qc.invalidateQueries({ queryKey: ['my-products'] })
      setMsg('Product added!')
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to add product.')
    }
  }

  async function addKb(e: FormEvent) {
    e.preventDefault()
    setErr(''); setMsg('')
    try {
      await createKnowledge({
        title: kbTitle.trim(),
        category: kbCat.trim(),
        content: kbContent.trim(),
      })
      setKbTitle(''); setKbContent('')
      qc.invalidateQueries({ queryKey: ['my-kb'] })
      setMsg('Knowledge article added with synced embedding!')
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to add article.')
    }
  }

  async function addOrder(e: FormEvent) {
    e.preventDefault()
    setErr(''); setMsg('')
    try {
      await createOrder({
        order_number: ordNum.trim(),
        customer_name: ordCust.trim(),
        status: ordStatus,
        total_amount: Number(ordTotal),
      })
      setOrdNum(''); setOrdCust(''); setOrdTotal('')
      qc.invalidateQueries({ queryKey: ['my-orders'] })
      setMsg('Order created!')
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Failed to create order.')
    }
  }

  async function runAgentTest(kind: 'sales' | 'support') {
    setErr('')
    try {
      if (kind === 'sales') {
        const res = await askSalesAgent(testQuery.trim())
        setTestOut(`[Sales • ${res.generation_mode || 'deterministic'}]\n${res.answer || res.message || ''}`)
      } else {
        const res = await askServiceAgent(testQuery.trim(), testName.trim() || undefined)
        const inner = res.result || res
        setTestOut(`[Support • ${res.intent || '-'}]\n${inner.answer || ''}`)
      }
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Agent request failed.')
    }
  }

  return (
    <div className="dash-shell">
      <aside className="dash-sidebar">
        <div className="dash-logo">
          <span className="brand-mark"><Sparkles size={16} /></span>
          <span>HelixCommerce</span>
        </div>
        <div className="dash-role-badge">
          <Store size={13} />
          <div>
            <strong>{bizQ.data?.name || user?.business_name || 'My Store'}</strong>
            <small>{user?.role} • {user?.email}</small>
          </div>
        </div>

        <nav className="dash-nav">
          <button className={tab === 'dashboard' ? 'active' : ''} onClick={() => setTab('dashboard')}>
            <LayoutDashboard size={16} /> Dashboard
          </button>
          <button className={tab === 'profile' ? 'active' : ''} onClick={() => setTab('profile')}>
            <Store size={16} /> My Store Profile
          </button>
          <button className={tab === 'products' ? 'active' : ''} onClick={() => setTab('products')}>
            <ShoppingBag size={16} /> Products
          </button>
          <button className={tab === 'kb' ? 'active' : ''} onClick={() => setTab('kb')}>
            <BookOpen size={16} /> Knowledge Base
          </button>
          <button className={tab === 'orders' ? 'active' : ''} onClick={() => setTab('orders')}>
            <Package size={16} /> Orders
          </button>
          <button className={tab === 'agents' ? 'active' : ''} onClick={() => setTab('agents')}>
            <Bot size={16} /> AI Agents
          </button>
        </nav>

        <div className="dash-sidebar-footer">
          {bizSlug && (
            <Link to={`/${bizSlug}`} className="dash-ghost-btn">
              <ExternalLink size={15} /> Open My Storefront
            </Link>
          )}
          <button className="dash-logout-btn" onClick={logout}><LogOut size={15} /> Sign Out</button>
        </div>
      </aside>

      <main className="dash-main">
        {msg && <div className="success-banner">{msg}</div>}
        {err && <div className="error-banner">{err}</div>}

        {tab === 'dashboard' && (
          <section>
            <header className="dash-header">
              <h1>{bizQ.data?.name || 'My Store'}</h1>
              <p>This workspace is strictly locked to your business account. Other businesses are completely isolated.</p>
            </header>
            <div className="kpi-grid">
              <div className="kpi-card"><span>Products</span><strong>{prodsQ.data?.products.length ?? 0}</strong></div>
              <div className="kpi-card"><span>Knowledge Articles</span><strong>{kbQ.data?.length ?? 0}</strong></div>
              <div className="kpi-card"><span>Orders</span><strong>{ordersQ.data?.orders.length ?? 0}</strong></div>
            </div>
            {bizSlug && (
              <div className="panel">
                <h3>Your Customer Storefront</h3>
                <p>Share this link with customers so they browse only your catalog and chat with your store-grounded AI agents:</p>
                <Link className="btn-link" to={`/${bizSlug}`}>/shop/{bizSlug} <ExternalLink size={14} /></Link>
              </div>
            )}
          </section>
        )}

        {tab === 'profile' && (
          <section>
            <header className="dash-header">
              <h1>Store Profile &amp; AI Tone</h1>
              <p>Both Sales and Support agents read these settings to stay strictly grounded to your business.</p>
            </header>
            <form className="panel form-grid" onSubmit={saveProfile}>
              <label>Business Name<input required value={pName} onChange={(e) => setPName(e.target.value)} /></label>
              <label>Industry<input required value={pIndustry} onChange={(e) => setPIndustry(e.target.value)} /></label>
              <label>Currency<input value={pCurrency} onChange={(e) => setPCurrency(e.target.value)} /></label>
              <label>Timezone<input value={pTimezone} onChange={(e) => setPTimezone(e.target.value)} /></label>
              <label className="span-2">AI Assistant Tone<input value={pTone} onChange={(e) => setPTone(e.target.value)} /></label>
              <label className="span-2">Website<input value={pWebsite} onChange={(e) => setPWebsite(e.target.value)} /></label>
              <label className="span-2">Description<textarea rows={3} value={pDesc} onChange={(e) => setPDesc(e.target.value)} /></label>
              <div className="span-2"><button type="submit" className="btn-primary">Save Changes</button></div>
            </form>
          </section>
        )}

        {tab === 'products' && (
          <section>
            <header className="dash-header"><h1>Products &amp; Inventory</h1></header>
            <form className="panel form-grid" onSubmit={addProduct}>
              <label>Name *<input required value={prodName} onChange={(e) => setProdName(e.target.value)} /></label>
              <label>Category<input value={prodCat} onChange={(e) => setProdCat(e.target.value)} /></label>
              <label>Price *<input required type="number" step="0.01" min="0.01" value={prodPrice} onChange={(e) => setProdPrice(e.target.value)} /></label>
              <label>Stock *<input required type="number" min="0" value={prodStock} onChange={(e) => setProdStock(e.target.value)} /></label>
              <label className="span-2">Description<input value={prodDesc} onChange={(e) => setProdDesc(e.target.value)} /></label>
              <div className="span-2"><button type="submit" className="btn-primary">Add Product</button></div>
            </form>
            <div className="panel table-wrap">
              <table>
                <thead><tr><th>Name</th><th>Category</th><th>Price</th><th>Stock</th><th></th></tr></thead>
                <tbody>
                  {(prodsQ.data?.products || []).map((p) => (
                    <tr key={p.id}>
                      <td><strong>{p.name}</strong></td><td>{p.category || '-'}</td><td>{pCurrency} {p.price}</td><td>{p.stock_quantity}</td>
                      <td>
                        <button className="btn-sm danger" onClick={async () => { await deleteProduct(p.id); qc.invalidateQueries({ queryKey: ['my-products'] }) }}>
                          <Trash2 size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'kb' && (
          <section>
            <header className="dash-header">
              <h1>Knowledge Base</h1>
              <p>Embeddings are generated and updated automatically via FastAPI on every change.</p>
            </header>
            <form className="panel form-grid" onSubmit={addKb}>
              <label>Title *<input required value={kbTitle} onChange={(e) => setKbTitle(e.target.value)} /></label>
              <label>Category *<input required value={kbCat} onChange={(e) => setKbCat(e.target.value)} placeholder="shipping, return, refund, payment" /></label>
              <label className="span-2">Content *<textarea required rows={3} value={kbContent} onChange={(e) => setKbContent(e.target.value)} /></label>
              <div className="span-2"><button type="submit" className="btn-primary">Add Article</button></div>
            </form>
            <div className="panel table-wrap">
              <table>
                <thead><tr><th>Title</th><th>Category</th><th>Content</th><th></th></tr></thead>
                <tbody>
                  {(kbQ.data || []).map((d) => (
                    <tr key={d.id}>
                      <td><strong>{d.title}</strong></td><td><span className="pill">{d.category}</span></td><td>{d.content}</td>
                      <td>
                        <button className="btn-sm danger" onClick={async () => { await deleteKnowledge(d.id); qc.invalidateQueries({ queryKey: ['my-kb'] }) }}>
                          <Trash2 size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'orders' && (
          <section>
            <header className="dash-header">
              <h1>Orders</h1>
              <p>Storefront order lookup verifies both order number and customer name.</p>
            </header>
            <form className="panel form-grid" onSubmit={addOrder}>
              <label>Order Number *<input required value={ordNum} onChange={(e) => setOrdNum(e.target.value)} placeholder="ORD-1003" /></label>
              <label>Customer Name *<input required value={ordCust} onChange={(e) => setOrdCust(e.target.value)} /></label>
              <label>Status
                <select value={ordStatus} onChange={(e) => setOrdStatus(e.target.value)}>
                  <option value="pending">pending</option>
                  <option value="processing">processing</option>
                  <option value="shipped">shipped</option>
                  <option value="delivered">delivered</option>
                  <option value="cancelled">cancelled</option>
                </select>
              </label>
              <label>Total Amount *<input required type="number" min="0.01" step="0.01" value={ordTotal} onChange={(e) => setOrdTotal(e.target.value)} /></label>
              <div className="span-2"><button type="submit" className="btn-primary">Create Order</button></div>
            </form>
            <div className="panel table-wrap">
              <table>
                <thead><tr><th>Order #</th><th>Customer</th><th>Status</th><th>Total</th><th></th></tr></thead>
                <tbody>
                  {(ordersQ.data?.orders || []).map((o) => (
                    <tr key={o.id}>
                      <td><strong>{o.order_number}</strong></td>
                      <td>{o.customer_name}</td>
                      <td>
                        <select
                          value={o.status}
                          onChange={async (e) => {
                            await updateOrder(o.id, { status: e.target.value })
                            qc.invalidateQueries({ queryKey: ['my-orders'] })
                          }}
                        >
                          <option value="pending">pending</option>
                          <option value="processing">processing</option>
                          <option value="shipped">shipped</option>
                          <option value="delivered">delivered</option>
                          <option value="cancelled">cancelled</option>
                        </select>
                      </td>
                      <td>{pCurrency} {o.total_amount}</td>
                      <td>
                        <button className="btn-sm danger" onClick={async () => { await deleteOrder(o.id); qc.invalidateQueries({ queryKey: ['my-orders'] }) }}>
                          <Trash2 size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {tab === 'agents' && (
          <section>
            <header className="dash-header">
              <h1>AI Agents</h1>
              <p>Control and test your business-grounded Sales &amp; Support agents.</p>
            </header>

            {user?.role === 'owner' && (
              <div className="panel agent-toggles">
                {['sales', 'support'].map((agent) => {
                  const enabled = Boolean(agentsQ.data?.agents?.[agent]?.enabled ?? true)
                  return (
                    <label key={agent} className="toggle-card">
                      <input
                        type="checkbox"
                        checked={enabled}
                        onChange={async (e) => {
                          await updateAgent(agent, e.target.checked)
                          qc.invalidateQueries({ queryKey: ['my-agents'] })
                        }}
                      />
                      <span><strong>{agent.toUpperCase()} Agent</strong> ({enabled ? 'Enabled' : 'Disabled'})</span>
                    </label>
                  )
                })}
              </div>
            )}

            <div className="panel form-grid">
              <h3>Test Your Grounded Agents</h3>
              <label className="span-2">Customer Query<input value={testQuery} onChange={(e) => setTestQuery(e.target.value)} placeholder="Ask about shipping, products, or ORD-1001..." /></label>
              <label className="span-2">Customer Name (optional, for order verification)<input value={testName} onChange={(e) => setTestName(e.target.value)} placeholder="e.g., Ayesha Khan" /></label>
              <div className="row-actions span-2">
                <button type="button" className="btn-primary" onClick={() => runAgentTest('sales')}>Test Sales Agent</button>
                <button type="button" className="btn-secondary" onClick={() => runAgentTest('support')}>Test Support Agent</button>
              </div>
              {testOut && <pre className="test-output span-2">{testOut}</pre>}
            </div>
          </section>
        )}
      </main>
    </div>
  )
}
