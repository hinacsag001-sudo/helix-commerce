import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  ArrowLeft,
  ArrowRight,
  Bot,
  Check,
  LoaderCircle,
  LogIn,
  Package,
  Send,
  ShieldCheck,
  ShoppingBag,
  Sparkles,
  Store,
} from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import {
  getStorefront,
  sendStoreMessage,
  type ChatSource,
  type StorefrontProduct,
} from '../api/client'
import '../App.css'

type ChatMessage = {
  id: number
  sender: 'user' | 'bot'
  text: string
  pending?: boolean
  agent?: string
  generationMode?: string
  products?: StorefrontProduct[]
  sources?: ChatSource[]
  order?: { order_number: string; status: string; total_amount?: number }
  requiresVerification?: boolean
}

function ProductCard({ product, currency }: { product: StorefrontProduct; currency: string }) {
  return (
    <article className="product-card">
      <div className="product-visual" aria-hidden="true">
        <span className="product-category">{product.category || 'General'}</span>
        <ShoppingBag size={42} strokeWidth={1.4} />
      </div>
      <div className="product-content">
        <div>
          <h3>{product.name}</h3>
          <p>{product.description || 'No description available.'}</p>
        </div>
        <div className="product-footer">
          <strong>{currency} {Number(product.price).toLocaleString()}</strong>
          <span className={product.in_stock ? 'stock available' : 'stock unavailable'}>
            {product.in_stock ? <><Check size={14} /> In stock</> : 'Out of stock'}
          </span>
        </div>
      </div>
    </article>
  )
}

function ChatPanel({
  storeIdentifier,
  storeName,
  currency,
}: {
  storeIdentifier: string
  storeName: string
  currency: string
}) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 1,
      sender: 'bot',
      text: `Hello! I'm the ${storeName} AI assistant. Ask me about our products, prices, shipping/return policies, or track your order.`,
      agent: 'assistant',
    },
  ])
  const [query, setQuery] = useState('')
  const [customerName, setCustomerName] = useState('')
  const [showNameInput, setShowNameInput] = useState(false)
  const [lastOrderQuery, setLastOrderQuery] = useState('')
  const [sending, setSending] = useState(false)
  const messagesRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    setMessages([
      {
        id: 1,
        sender: 'bot',
        text: `Hello! I'm the ${storeName} AI assistant. Ask me about our products, prices, shipping/return policies, or track your order.`,
        agent: 'assistant',
      },
    ])
    setQuery('')
    setCustomerName('')
    setShowNameInput(false)
    setLastOrderQuery('')
  }, [storeIdentifier, storeName])

  useEffect(() => {
    messagesRef.current?.scrollTo({
      top: messagesRef.current.scrollHeight,
      behavior: 'smooth',
    })
  }, [messages])

  async function submitChatQuery(cleanQuery: string, overrideName?: string) {
    if (!cleanQuery || sending) return
    const activeName = (overrideName !== undefined ? overrideName : customerName).trim()

    const userId = Date.now()
    const pendingId = userId + 1
    setMessages((current) => [
      ...current,
      { id: userId, sender: 'user', text: overrideName ? `${cleanQuery} (Name: ${activeName})` : cleanQuery },
      { id: pendingId, sender: 'bot', text: 'Checking store records...', pending: true },
    ])
    setSending(true)

    try {
      const data = await sendStoreMessage(
        storeIdentifier,
        cleanQuery,
        activeName || undefined,
      )
      const resp = data.response || {}
      if (resp.requires_verification) {
        setShowNameInput(true)
        setLastOrderQuery(
          resp.order_number_hint ? `Check order ${resp.order_number_hint}` : cleanQuery,
        )
      } else if (resp.order) {
        setShowNameInput(false)
        setLastOrderQuery('')
        setCustomerName('')
      }
      setMessages((current) =>
        current.map((message) =>
          message.id === pendingId
            ? {
                ...message,
                text: resp.answer || resp.message || 'I could not find an answer to your question.',
                pending: false,
                agent: resp.agent,
                generationMode: resp.generation_mode,
                products: resp.products,
                sources: resp.sources,
                order: resp.order,
                requiresVerification: resp.requires_verification,
              }
            : message,
        ),
      )
    } catch (error) {
      setMessages((current) =>
        current.map((message) =>
          message.id === pendingId
            ? {
                ...message,
                text: `Sorry, something went wrong: ${error instanceof Error ? error.message : 'Please try again.'}`,
                pending: false,
              }
            : message,
        ),
      )
    } finally {
      setSending(false)
    }
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const cleanQuery = query.trim()
    if (!cleanQuery || sending) return
    setQuery('')
    await submitChatQuery(cleanQuery)
  }

  async function handleVerifySubmit(event: FormEvent) {
    event.preventDefault()
    const name = customerName.trim()
    if (!name || sending) return
    const targetQuery = lastOrderQuery || query.trim() || 'Where is my order?'
    await submitChatQuery(targetQuery, name)
  }

  return (
    <section className="chat-section" id="support" aria-labelledby="support-title">
      <div className="chat-heading">
        <div className="chat-icon"><Bot size={22} /></div>
        <div>
          <span className="eyebrow">{storeName} AI</span>
          <h2 id="support-title">Sales &amp; customer support</h2>
        </div>
      </div>
      <p className="chat-description">
        Grounded exclusively to {storeName}&apos;s live catalog, policies, and orders. Order tracking requires both order number and customer name.
      </p>

      <div className="chat-messages" ref={messagesRef} aria-live="polite">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.sender === 'user' ? 'user-message' : 'bot-message'}`}
          >
            <div className="message-body">
              {message.agent && message.sender === 'bot' && (
                <div className="message-meta">
                  <span className="meta-pill">{message.agent}</span>
                  {message.generationMode && <span className="meta-pill subtle">{message.generationMode}</span>}
                </div>
              )}
              <div className="message-text">
                {message.pending && <LoaderCircle className="spinner" size={15} />}
                <span>{message.text}</span>
              </div>

              {message.order && (
                <div className="chat-order-card">
                  <Package size={16} />
                  <div>
                    <strong>{message.order.order_number}</strong>
                    <span>Status: <b>{message.order.status}</b></span>
                    {message.order.total_amount != null && (
                      <span>{currency} {Number(message.order.total_amount).toLocaleString()}</span>
                    )}
                  </div>
                </div>
              )}

              {message.products && message.products.length > 0 && (
                <div className="chat-products-list">
                  {message.products.map((product) => (
                    <div key={product.id} className="chat-product-chip">
                      <div>
                        <strong>{product.name}</strong>
                        <small>{product.category || 'Product'}</small>
                      </div>
                      <span className="chip-price">
                        {currency} {Number(product.price).toLocaleString()}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {message.sources && message.sources.length > 0 && (
                <div className="chat-sources">
                  <ShieldCheck size={13} /> Sources: {message.sources.map((s) => s.title).join(', ')}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {showNameInput && (
        <form className="verify-bar" onSubmit={handleVerifySubmit}>
          <label htmlFor="verify-name">Full name on order:</label>
          <input
            id="verify-name"
            value={customerName}
            onChange={(e) => setCustomerName(e.target.value)}
            placeholder="e.g., Ayesha Khan"
            autoFocus
          />
          <button
            type="submit"
            className="verify-btn"
            disabled={sending || !customerName.trim()}
          >
            Verify
          </button>
        </form>
      )}

      <form className="chat-input" onSubmit={handleSubmit}>
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={`Ask ${storeName} a question...`}
          maxLength={2000}
          aria-label="Chat message"
        />
        <button type="submit" disabled={sending || !query.trim()} aria-label="Send message">
          <Send size={18} />
          <span>Send</span>
        </button>
      </form>
    </section>
  )
}

export default function StorefrontPage() {
  const { storeSlug = '1' } = useParams()
  const { data, isLoading, error } = useQuery({
    queryKey: ['storefront', storeSlug],
    queryFn: () => getStorefront(storeSlug),
  })

  if (isLoading) {
    return (
      <main className="loading-state" role="status">
        <LoaderCircle className="spinner" size={28} />
        Loading store...
      </main>
    )
  }

  if (error) {
    return (
      <main className="error-state" role="alert">
        <Store size={36} />
        <h1>Store unavailable</h1>
        <p>{error instanceof Error ? error.message : 'Please try again.'}</p>
        <Link className="hero-action" to="/"><ArrowLeft size={16} /> All stores</Link>
      </main>
    )
  }

  if (!data) return null
  const currency = data.business.currency || 'PKR'

  return (
    <div className="app">
      <header className="site-header">
        <Link className="brand" to={`/${data.business.slug || data.business.id}`}>
          <span className="brand-mark"><Sparkles size={18} /></span>
          <span>{data.business.name}</span>
        </Link>
        <nav aria-label="Store navigation">
          <Link to="/">Stores</Link>
          <a href="#products">Shop</a>
          <a href="#support">AI Support</a>
          <Link className="btn-link-compact" to="/login"><LogIn size={15} /> Sign In</Link>
        </nav>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <span className="eyebrow">{data.business.industry || 'Featured Store'}</span>
            <h1>{data.business.name}</h1>
            <p>{data.business.description || 'Explore our collection and find products that suit your needs.'}</p>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              <a className="hero-action" href="#products">
                Explore collection <ArrowRight size={18} />
              </a>
              <a className="hero-action secondary-action" href="#support">
                Chat with AI
              </a>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="orbit orbit-one" />
            <div className="orbit orbit-two" />
            <div className="helix-mark"><span /><span /><span /></div>
          </div>
        </section>

        <section className="products-section" id="products">
          <div className="section-heading">
            <div>
              <span className="eyebrow">Curated for you</span>
              <h2>Featured collection</h2>
            </div>
            <span className="product-count">{data.total_products} products</span>
          </div>
          {data.products.length === 0 ? (
            <div className="empty-state">No products are currently available.</div>
          ) : (
            <div className="products-grid">
              {data.products.map((product) => (
                <ProductCard key={product.id} product={product} currency={currency} />
              ))}
            </div>
          )}
        </section>

        <ChatPanel
          storeIdentifier={data.business.slug || String(data.business.id)}
          storeName={data.business.name}
          currency={currency}
        />
      </main>

      <footer>
        <span>{data.business.name}</span>
        <span>Powered by HelixCommerce</span>
      </footer>
    </div>
  )
}
