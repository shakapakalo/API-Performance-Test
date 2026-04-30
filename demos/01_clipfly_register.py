"""
Demo: POST /api/clipfly/register
Register a throwaway Clipfly account and get a Bearer token.

Run:
    pip install requests
    python 01_clipfly_register.py
"""
import os, requests
import json

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

def main():
    url = f"{BASE_URL}/clipfly/register"
    print(f"POST {url}")
    r = requests.post(url, timeout=120)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Token:", data["token"][:60], "...")

if __name__ == "__main__":
    main()
