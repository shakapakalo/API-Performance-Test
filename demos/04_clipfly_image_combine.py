"""
Demo: POST /api/clipfly/image-combine
Combine 2-5 source images into one with a prompt.

Body:
    prompt    (str, required)
    images    (list, required, 2-5 items) -> [{image_url|image_b64}, ...]
    size_id   (str, optional)
    token     (str, optional)

Run:
    pip install requests
    python 04_clipfly_image_combine.py
"""
import base64
import json
import os
import os, requests

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

# Provide either URLs or local paths. Mix-and-match is fine.
SOURCES = [
    {"image_url": "https://picsum.photos/seed/a/768/768"},
    {"image_url": "https://picsum.photos/seed/b/768/768"},
    # {"local": "./me.jpg"},
]

PROMPT = "place both subjects together in a magical forest, cinematic"
SIZE_ID = "16:9"


def _normalize(item):
    if "local" in item and os.path.exists(item["local"]):
        with open(item["local"], "rb") as f:
            return {"image_b64": base64.b64encode(f.read()).decode()}
    return item


def main():
    url = f"{BASE_URL}/clipfly/image-combine"
    payload = {
        "prompt": PROMPT,
        "size_id": SIZE_ID,
        "images": [_normalize(s) for s in SOURCES],
    }
    print(f"POST {url}")
    print("Generating... (30-120s)")
    r = requests.post(url, json=payload, timeout=600)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Image URL:", data["url"])


if __name__ == "__main__":
    main()
