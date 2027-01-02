import { useQuery } from '@tanstack/react-query'
import { ArrowRight, LogIn, Sparkles, Store } from 'lucide-react'
import { Link, Navigate, useSearchParams } from 'react-router-dom'
import { listPublicStores } from '../api/client'
import '../Dashboard.css'

export default function StoreDirectoryPage() {
  const [params] = useSearchParams()
  const legacyBusinessId = params.get('business_id')

  const { data, isLoading, error } = useQuery({
    queryKey: ['public-stores'],
    queryFn: listPublicStores,
  })

  // Preserve backward compatibility for /shop/?business_id=1 links.
  if (legacyBusinessId && /^\d+$/.test(legacyBusinessId)) {
    return <Navigate to={`/${legacyBusinessId}`} replace />
  }

  return (
    <div className="directory-shell">
      <header className="site-header">
        <Link className="brand" to="/">
          <span className="brand-mark"><Sparkles size={18} /></span>
          <span>HelixCommerce</span>
        </Link>
        <nav>
          <Link className="btn-link" to="/login">
            <LogIn size={16} /> Admin / Business Sign In
          </Link>
        </nav>
      </header>

      <main className="directory-main">
        <div className="directory-hero">
          <span className="eyebrow">Multi-Store AI Commerce</span>
          <h1>Choose a store to explore.</h1>
          <p>
            Every storefront below runs its own isolated catalog, policies, orders, and business-grounded AI Sales &amp; Support agents.
          </p>
        </div>

        {isLoading && <p className="muted-center">Loading active stores...</p>}
        {error && <p className="error-banner">{error instanceof Error ? error.message : 'Unable to load stores.'}</p>}

        <div className="store-cards-grid">
          {(data?.stores || []).map((store) => (
            <Link key={store.id} to={`/${store.slug || store.id}`} className="store-tile">
              <div className="store-tile-icon"><Store size={24} /></div>
              <span className="badge">{store.industry || 'E-commerce'}</span>
              <h2>{store.name}</h2>
              <p>{store.description || 'Browse products and chat with our store assistant.'}</p>
              <span className="store-tile-cta">
                Visit storefront <ArrowRight size={16} />
              </span>
            </Link>
          ))}
        </div>
      </main>
    </div>
  )
}
