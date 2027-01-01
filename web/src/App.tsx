import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  ArrowRight,
  Bot,
  Check,
  LoaderCircle,
  Send,
  ShoppingBag,
  Sparkles,
  Store,
} from 'lucide-react'
import { getStorefront, sendStoreMessage, type StorefrontProduct } from './api/storefront'
import './App.css'

type ChatMessage = {
  id: number
  sender: 'user' | 'bot'
  text: string
  pending?: boolean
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

function ChatPanel({ businessId }: { businessId: number }) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    { id: 1, sender: 'bot', text: 'Hello! How can I help you today?' },
  ])
  const [query, setQuery] = useState('')
  const [sending, setSending] = useState(false)
  const messagesRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesRef.current?.scrollTo({
      top: messagesRef.current.scrollHeight,
      behavior: 'smooth',
    })
  }, [messages])

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const cleanQuery = query.trim()
    if (!cleanQuery || sending) return

    const userId = Date.now()
    const pendingId = userId + 1
    setMessages((current) => [
      ...current,
      { id: userId, sender: 'user', text: cleanQuery },
      { id: pendingId, sender: 'bot', text: 'Thinking...', pending: true },
    ])
    setQuery('')
    setSending(true)

    try {
      const data = await sendStoreMessage(businessId, cleanQuery)
      setMessages((current) =>
        current.map((message) =>
          message.id === pendingId
            ? {
                ...message,
                text: data.response.answer || 'I could not find an answer to your question.',
                pending: false,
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

  return (
    <section className="chat-section" id="support" aria-labelledby="support-title">
      <div className="chat-heading">
        <div className="chat-icon"><Bot size={22} /></div>
        <div>
          <span className="eyebrow">Helix AI</span>
          <h2 id="support-title">Customer support</h2>
        </div>
      </div>
      <p className="chat-description">Ask about products, policies, orders, and services.</p>
      <div className="chat-messages" ref={messagesRef} aria-live="polite">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.sender === 'user' ? 'user-message' : 'bot-message'}`}
          >
            {message.pending && <LoaderCircle className="spinner" size={15} />}
            {message.text}
          </div>
        ))}
      </div>
      <form className="chat-input" onSubmit={handleSubmit}>
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Ask a question..."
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

function App() {
  const params = new URLSearchParams(window.location.search)
  const requestedId = Number(params.get('business_id') || 1)
  const businessId = Number.isInteger(requestedId) && requestedId > 0 ? requestedId : 1
  const { data, isLoading, error } = useQuery({
    queryKey: ['storefront', businessId],
    queryFn: () => getStorefront(businessId),
  })

  if (isLoading) {
    return (
      <main className="loading-state" role="status">
        <LoaderCircle className="spinner" size={28} />
        Loading your store...
      </main>
    )
  }

  if (error) {
    return (
      <main className="error-state" role="alert">
        <Store size={36} />
        <h1>Store unavailable</h1>
        <p>{error instanceof Error ? error.message : 'Please try again.'}</p>
      </main>
    )
  }

  if (!data) return null
  const currency = data.business.currency || ''

  return (
    <div className="app">
      <header className="site-header">
        <a className="brand" href="/shop/" aria-label={`${data.business.name} home`}>
          <span className="brand-mark"><Sparkles size={18} /></span>
          <span>{data.business.name}</span>
        </a>
        <nav aria-label="Store navigation">
          <a href="#products">Shop</a>
          <a href="#support">AI Support</a>
        </nav>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <span className="eyebrow">Welcome to {data.business.name}</span>
            <h1>Discover something<br />worth choosing.</h1>
            <p>{data.business.description || 'Explore our collection and find products that suit your needs.'}</p>
            <a className="hero-action" href="#products">
              Explore collection <ArrowRight size={18} />
            </a>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="orbit orbit-one" />
            <div className="orbit orbit-two" />
            <div className="helix-mark">
              <span /><span /><span />
            </div>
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

        <ChatPanel businessId={businessId} />
      </main>

      <footer>
        <span>{data.business.name}</span>
        <span>Powered by HelixCommerce</span>
      </footer>
    </div>
  )
}

export default App
