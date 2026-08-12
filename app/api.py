import requests

from .config import BASE_URL


class ApiClient:
    def __init__(self):
        self.token = None
        self.user = None

    def _headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def register(self, email, username, password):
        r = requests.post(
            f"{BASE_URL}/auth/register",
            json={"email": email, "username": username, "password": password},
            timeout=10,
        )
        return self._handle(r)

    def login(self, username, password):
        r = requests.post(
            f"{BASE_URL}/auth/login",
            data={"username": username, "password": password},
            timeout=10,
        )
        return self._handle(r)

    def list_transactions(self, category=None):
        url = f"{BASE_URL}/transactions"
        if category:
            url += f"?category={category}"
        return self._handle(requests.get(url, headers=self._headers(), timeout=10))

    def create_transaction(self, kind, category, amount, description, date=None):
        r = requests.post(
            f"{BASE_URL}/transactions",
            headers=self._headers(),
            json={
                "kind": kind,
                "category": category,
                "amount": amount,
                "description": description,
                "date": date,
            },
            timeout=10,
        )
        return self._handle(r)

    def delete_transaction(self, tx_id):
        return self._handle(
            requests.delete(f"{BASE_URL}/transactions/{tx_id}", headers=self._headers(), timeout=10)
        )

    def list_budgets(self):
        return self._handle(requests.get(f"{BASE_URL}/budgets", headers=self._headers(), timeout=10))

    def create_budget(self, period, category, limit_amount):
        r = requests.post(
            f"{BASE_URL}/budgets",
            headers=self._headers(),
            json={"period": period, "category": category, "limit_amount": limit_amount},
            timeout=10,
        )
        return self._handle(r)

    def delete_budget(self, budget_id):
        return self._handle(
            requests.delete(f"{BASE_URL}/budgets/{budget_id}", headers=self._headers(), timeout=10)
        )

    def get_stats(self):
        return self._handle(requests.get(f"{BASE_URL}/transactions/stats", headers=self._headers(), timeout=10))

    @staticmethod
    def _handle(r):
        try:
            data = r.json()
        except Exception:
            data = {"detail": r.text}
        if r.status_code >= 400:
            detail = data.get("detail", "Неизвестная ошибка") if isinstance(data, dict) else data
            raise ApiError(detail)
        return data


class ApiError(Exception):
    pass
