"""
Demo: POST /api/clipfly/image-to-image
Transform a source image with a text prompt.

Body (one of image_b64 / image_url is required):
    prompt     (str, required)
    image_url  (str, optional) -> public URL to source image
    image_b64  (str, optional) -> base64 of source image bytes
    token      (str, optional)

Run:
    pip install requests
    python 03_clipfly_image_to_image.py
"""
import base64
import json
import os
import os, requests

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

# ---- Choose ONE of the two below ----
IMAGE_URL  = "https://picsum.photos/seed/demo/768/768"   # easy: public URL
LOCAL_PATH = None                                        # or set to e.g. "./photo.jpg"

PROMPT = "make it look like a pixar animated movie still, vibrant colors"


def main():
    url = f"{BASE_URL}/clipfly/image-to-image"
    payload = {"prompt": PROMPT}

    if LOCAL_PATH and os.path.exists(LOCAL_PATH):
        with open(LOCAL_PATH, "rb") as f:
            payload["image_b64"] = base64.b64encode(f.read()).decode()
        print(f"Using local file: {LOCAL_PATH}")
    else:
        payload["image_url"] = IMAGE_URL
        print(f"Using URL: {IMAGE_URL}")

    print(f"POST {url}")
    print("Generating... (30-90s)")
    r = requests.post(url, json=payload, timeout=600)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Image URL:", data["url"])


if __name__ == "__main__":
    main()
