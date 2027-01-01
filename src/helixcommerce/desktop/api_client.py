
import httpx


class HelixAPIClient:

    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")
        self.access_token = None

    def login(self, email, password):
        response = httpx.post(
            f"{self.base_url}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=10
        )

        response.raise_for_status()

        data = response.json()
        self.access_token = data["access_token"]

        return data

    def get_agents(self):
        response = httpx.get(
            f"{self.base_url}/agents/",
            headers=self._get_headers(),
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    def update_agent(self, agent_name, enabled):
        response = httpx.patch(
            f"{self.base_url}/agents/{agent_name}",
            headers=self._get_headers(),
            json={"enabled": enabled},
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    def get_sales_recommendations(self, customer_query):
        response = httpx.post(
            f"{self.base_url}/sales/recommendations",
            headers=self._get_headers(),
            json={
                "customer_query": customer_query
            },
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    def get_service_response(self, customer_query):
        response = httpx.post(
            f"{self.base_url}/service/chat",
            headers=self._get_headers(),
            json={
                "customer_query": customer_query
            },
            timeout=30
        )

        response.raise_for_status()
        return response.json()


    def _get_headers(self):

        if not self.access_token:
            raise ValueError("Please login first.")

        return {
            "Authorization": f"Bearer {self.access_token}"
        }
