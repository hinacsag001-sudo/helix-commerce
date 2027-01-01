export type StorefrontProduct = {
  id: number
  name: string
  description: string | null
  price: number
  category: string | null
  in_stock: boolean
}

export type StorefrontData = {
  business: {
    id: number
    name: string
    industry: string | null
    description: string | null
    currency: string | null
    website: string | null
  }
  total_products: number
  products: StorefrontProduct[]
}

export type ChatResponse = {
  store_name: string
  query: string
  response: {
    answer?: string
    agent?: string
  }
}

export async function getStorefront(businessId: number): Promise<StorefrontData> {
  const response = await fetch(`/store/${businessId}`)

  if (!response.ok) {
    throw new Error('The store could not be loaded.')
  }

  return response.json()
}

export async function sendStoreMessage(
  businessId: number,
  query: string,
): Promise<ChatResponse> {
  const response = await fetch(`/store/${businessId}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.detail || 'Unable to process your question.')
  }

  return data
}
