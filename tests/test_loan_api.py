import os
import requests
from dotenv import load_dotenv

# ✅ Force load the .env.local file from project root
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../.env.local'))

# ✅ Get the API key from env
API_KEY = os.getenv("API_SECRET_KEY")
print("🔐 TEST API KEY:", API_KEY)  # Optional: comment this after first success

# ✅ Base URL for your Flask app
BASE_URL = "http://localhost:5000"

# ✅ Standard headers for secured routes
HEADERS = {
    "Content-Type": "application/json",
    "X-API-KEY": API_KEY
}

# ✅ Health check route (no auth required)
def test_ping():
    res = requests.get(f"{BASE_URL}/ping")
    assert res.status_code == 200
    assert res.json().get("message") == "pong"

# ✅ Happy path: valid loan application
def test_valid_loan_application():
    payload = {
        "name": "TestUser",
        "age": 30,
        "income": 30000,
        "loan_amount": 200000
    }
    res = requests.post(f"{BASE_URL}/check-loan-eligibility", json=payload, headers=HEADERS)
    assert res.status_code == 200
    data = res.json()
    assert data["eligible"] is True
    assert data["approved_amount"] == 200000

# ✅ Validation test: missing age field
def test_missing_age():
    payload = {
        "name": "TestUser",
        "income": 30000,
        "loan_amount": 200000
    }
    res = requests.post(f"{BASE_URL}/check-loan-eligibility", json=payload, headers=HEADERS)
    assert res.status_code == 400
    assert "age" in res.json().get("reason", "").lower()

# ✅ Security test: missing or incorrect API key
def test_invalid_api_key():
    payload = {
        "name": "TestUser",
        "age": 25,
        "income": 30000,
        "loan_amount": 200000
    }
    bad_headers = dict(HEADERS)
    bad_headers["X-API-KEY"] = "wrong-key"
    res = requests.post(f"{BASE_URL}/check-loan-eligibility", json=payload, headers=bad_headers)
    assert res.status_code == 401
    assert res.json().get("error") == "Unauthorized access"
