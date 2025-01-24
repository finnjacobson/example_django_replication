# https://developer.paychex.com/documentation
from decouple import config
import requests



class PaychexAPI:
    client_id = config("PAYCHEX_CLIENT_ID", default=None)
    client_secret = config("PAYCHEX_CLIENT_SECRET", default=None)
    base_url = config("PAYCHEX_BASE_URL", default=None)
    access_token = None

    def authenticate(self):
        """Get an OAuth2 token to access the API."""
        url = f"{self.base_url}/oauth2/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }

        response = requests.post(url, headers=headers, data=data)
        response.raise_for_status()
        self.access_token = response.json().get("access_token")

    def create_payroll(self, payroll_data):
        if not self.access_token:
            raise ValueError("Сначала нужно выполнить аутентификацию!")

        url = f"{self.base_url}/v1/payroll"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

        response = requests.post(url, headers=headers, json=payroll_data)
        if response.status_code == 201:
            print("Payroll успешно создан:", response.json())
        else:
            print("Ошибка создания Payroll:", response.status_code, response.json())

