"""HTTP client for the HelixCommerce FastAPI backend. No direct DB access."""
import httpx


class HelixAPIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")
        self.access_token: str | None = None
        self.current_user: dict | None = None

    def set_base_url(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def clear_session(self) -> None:
        self.access_token = None
        self.current_user = None

    def _headers(self) -> dict[str, str]:
        if not self.access_token:
            raise ValueError("Please sign in first.")
        return {"Authorization": f"Bearer {self.access_token}"}

    def _request(self, method: str, path: str, *, json=None, auth: bool = True, timeout: float = 20.0):
        headers = self._headers() if auth else {}
        response = httpx.request(
            method,
            f"{self.base_url}{path}",
            headers=headers,
            json=json,
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()

    # ---------- Auth ----------
    def login(self, email: str, password: str) -> dict:
        data = self._request("POST", "/auth/login", json={"email": email, "password": password}, auth=False)
        self.access_token = data["access_token"]
        self.current_user = data.get("user")
        return data

    def register(self, full_name: str, email: str, password: str, business_name: str, industry: str) -> dict:
        return self._request(
            "POST",
            "/auth/register",
            json={
                "full_name": full_name,
                "email": email,
                "password": password,
                "business_name": business_name,
                "industry": industry,
            },
            auth=False,
        )

    def get_me(self) -> dict:
        return self._request("GET", "/auth/me")

    # ---------- Merchant (Business-Scoped) ----------
    def get_my_business(self) -> dict:
        return self._request("GET", "/businesses/")

    def update_my_business(self, business_id: int, payload: dict) -> dict:
        return self._request("PUT", f"/businesses/{business_id}", json=payload)

    def get_products(self) -> list[dict]:
        return self._request("GET", "/products/").get("products", [])

    def create_product(self, payload: dict) -> dict:
        return self._request("POST", "/products/", json=payload)

    def update_product(self, product_id: int, payload: dict) -> dict:
        return self._request("PUT", f"/products/{product_id}", json=payload)

    def delete_product(self, product_id: int) -> dict:
        return self._request("DELETE", f"/products/{product_id}")

    def get_knowledge_articles(self) -> list[dict]:
        return self._request("GET", "/knowledge-base/")

    def create_knowledge_article(self, payload: dict) -> dict:
        return self._request("POST", "/knowledge-base/", json=payload, timeout=45.0)

    def update_knowledge_article(self, doc_id: int, payload: dict) -> dict:
        return self._request("PUT", f"/knowledge-base/{doc_id}", json=payload, timeout=45.0)

    def delete_knowledge_article(self, doc_id: int) -> dict:
        return self._request("DELETE", f"/knowledge-base/{doc_id}")

    def get_orders(self) -> list[dict]:
        return self._request("GET", "/orders/").get("orders", [])

    def create_order(self, payload: dict) -> dict:
        return self._request("POST", "/orders/", json=payload)

    def update_order(self, order_id: int, payload: dict) -> dict:
        return self._request("PATCH", f"/orders/{order_id}", json=payload)

    def delete_order(self, order_id: int) -> dict:
        return self._request("DELETE", f"/orders/{order_id}")

    def get_agents(self) -> dict:
        return self._request("GET", "/agents/")

    def update_agent(self, agent_name: str, enabled: bool) -> dict:
        return self._request("PATCH", f"/agents/{agent_name}", json={"enabled": enabled})

    def get_sales_recommendations(self, customer_query: str) -> dict:
        return self._request("POST", "/sales/recommendations", json={"customer_query": customer_query}, timeout=30.0)

    def get_service_response(self, customer_query: str, customer_name: str | None = None) -> dict:
        payload = {"customer_query": customer_query}
        if customer_name:
            payload["customer_name"] = customer_name
        return self._request("POST", "/service/chat", json=payload, timeout=45.0)

    # ---------- Storefront Chat (Admin test / preview) ----------
    def storefront_chat(self, business_identifier: str | int, query: str, customer_name: str | None = None) -> dict:
        payload = {"query": query}
        if customer_name:
            payload["customer_name"] = customer_name
        return self._request("POST", f"/store/{business_identifier}/chat", json=payload, auth=False, timeout=45.0)

    # ---------- Platform Admin ----------
    def admin_overview(self) -> dict:
        return self._request("GET", "/admin/overview")

    def admin_list_users(self) -> list[dict]:
        return self._request("GET", "/admin/users").get("users", [])

    def admin_list_businesses(self) -> list[dict]:
        return self._request("GET", "/admin/businesses").get("businesses", [])

    def admin_create_business(self, payload: dict) -> dict:
        return self._request("POST", "/admin/businesses", json=payload)

    def admin_update_business(self, business_id: int, payload: dict) -> dict:
        return self._request("PUT", f"/admin/businesses/{business_id}", json=payload)

    def admin_delete_business(self, business_id: int) -> dict:
        return self._request("DELETE", f"/admin/businesses/{business_id}")

    def admin_list_products(self, business_id: int) -> list[dict]:
        return self._request("GET", f"/admin/businesses/{business_id}/products").get("products", [])

    def admin_create_product(self, business_id: int, payload: dict) -> dict:
        return self._request("POST", f"/admin/businesses/{business_id}/products", json=payload)

    def admin_delete_product(self, business_id: int, product_id: int) -> dict:
        return self._request("DELETE", f"/admin/businesses/{business_id}/products/{product_id}")

    def admin_list_kb(self, business_id: int) -> list[dict]:
        return self._request("GET", f"/admin/businesses/{business_id}/knowledge-base").get("articles", [])

    def admin_create_kb(self, business_id: int, payload: dict) -> dict:
        return self._request("POST", f"/admin/businesses/{business_id}/knowledge-base", json=payload, timeout=45.0)

    def admin_delete_kb(self, business_id: int, doc_id: int) -> dict:
        return self._request("DELETE", f"/admin/businesses/{business_id}/knowledge-base/{doc_id}")

    def admin_list_orders(self, business_id: int) -> list[dict]:
        return self._request("GET", f"/admin/businesses/{business_id}/orders").get("orders", [])

    def admin_create_order(self, business_id: int, payload: dict) -> dict:
        return self._request("POST", f"/admin/businesses/{business_id}/orders", json=payload)

    def admin_list_agents(self, business_id: int) -> dict:
        return self._request("GET", f"/admin/businesses/{business_id}/agents")

    def admin_update_agent(self, business_id: int, agent_name: str, enabled: bool) -> dict:
        return self._request(
            "PATCH",
            f"/admin/businesses/{business_id}/agents/{agent_name}",
            json={"enabled": enabled},
        )
