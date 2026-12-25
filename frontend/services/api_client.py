import os
import httpx


class ApiClient:
    def __init__(self, token: str | None = None):
        self.base_url = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1").rstrip("/")
        self.token = token

    def _headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def login(self, email: str, password: str):
        response = httpx.post(f"{self.base_url}/auth/login", json={"email": email, "password": password}, timeout=10)
        response.raise_for_status()
        return response.json()

    def get(self, path: str):
        response = httpx.get(f"{self.base_url}{path}", headers=self._headers(), timeout=15)
        response.raise_for_status()
        return response.json()

    def post(self, path: str, json: dict | None = None):
        response = httpx.post(f"{self.base_url}{path}", json=json or {}, headers=self._headers(), timeout=30)
        response.raise_for_status()
        return response.json()
