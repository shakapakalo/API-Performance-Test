"""
Demo: POST /api/clipfly/text-to-image
Generate an image from a text prompt.

Body:
    prompt   (str, required)
    size_id  (str, optional)  -> 1:1, 9:16, 16:9, 3:4, 4:3, 2:3, 3:2, 21:9
    token    (str, optional)  -> reuse a token from /clipfly/register

Run:
    pip install requests
    python 02_clipfly_text_to_image.py
"""
import os, requests
import json

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

def main():
    url = f"{BASE_URL}/clipfly/text-to-image"
    payload = {
        "prompt": "a cute red panda holding a tiny coffee cup, cinematic lighting",
        "size_id": "1:1",
    }
    print(f"POST {url}")
    print("Payload:", json.dumps(payload, indent=2))
    print("Generating... (30-90s)")
    r = requests.post(url, json=payload, timeout=600)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Image URL:", data["url"])

if __name__ == "__main__":
    main()
