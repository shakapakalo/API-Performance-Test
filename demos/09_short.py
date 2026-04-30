"""
Demo: POST /api/short
Shorten a long URL via spoo.me.

Body:
    url  (str, required)

Run:
    pip install requests
    python 09_short.py
"""
import os, requests
import json

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

def main():
    url = f"{BASE_URL}/short"
    payload = {"url": "https://www.google.com/search?q=hello+world+from+vps"}
    print(f"POST {url}")
    print("Payload:", json.dumps(payload, indent=2))
    r = requests.post(url, json=payload, timeout=60)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Short URL:", data["short_url"])

if __name__ == "__main__":
    main()
