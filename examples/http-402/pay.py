"""Buys a test eSIM with HTTP 402 (Machine Payments Protocol, method "stripe"). Charges nothing.

This is what a wallet does under the hood: read the challenge, ask the user, send the same request again
with a credential. Uses only the Python standard library.

    python3 pay.py
"""
import base64
import json
import re
import urllib.error
import urllib.request

API = "https://mcp.sunsy.app/buy/api"


def send(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(API + path, data, {"content-type": "application/json", "user-agent": "travel-esim-agent-kit", **(headers or {})}, method=method)
    try:
        response = urllib.request.urlopen(request, timeout=30)
    except urllib.error.HTTPError as error:  # 402 is an answer here, not a failure
        response = error
    return response.status, response.headers, json.load(response)


def decode(text):
    return json.loads(base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)))


def encode(value):
    return base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")


_, _, plans = send("GET", "/plans?destination=Japan&days=10&gb=5&currency=USD")
order = {"plan_id": plans["plans"][0]["plan_id"], "email": "you@example.com", "country": "US"}

# 1. The first request answers with 402 and the exact total.
status, headers, problem = send("POST", "/purchase", order)
challenge = dict(re.findall(r'(\w+)="([^"]*)"', headers["www-authenticate"]))
price = decode(challenge["request"])
print(status, problem["title"], "|", price["description"], "|", price["amount"], price["currency"])

# 2. Ask the user. A real wallet returns a shared payment token (spt_...) after the approval.
token = "spt_test_success"

# 3. The same request with the credential returns the eSIM.
credential = encode({"challenge": challenge, "payload": {"spt": token}})
status, headers, paid = send("POST", "/purchase", order, {"authorization": f"Payment {credential}"})
print(status, paid["status"], "|", paid["esim"]["activation_code"], "| test order:", paid["test"])
print("Receipt:", decode(headers["payment-receipt"])["status"])
