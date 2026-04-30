"""
Demo: POST /api/clipfly/image-to-video
Animate a source image into a video with a prompt.

Body:
    prompt     (str, required)
    image_url  (str, optional) | image_b64 (str, optional)  -> required one
    model      (str, optional) -> "veo" (default) | "seedance" | "lumen"
    voice      (str, optional) -> "none" (default)
    token      (str, optional)

Run:
    pip install requests
    python 06_clipfly_image_to_video.py

NOTE: Video generation can take 2-5 minutes.
"""
import base64
import json
import os
import os, requests

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

IMAGE_URL  = "https://picsum.photos/seed/video/768/1024"
LOCAL_PATH = None  # e.g. "./photo.jpg"

PROMPT = "the subject smiles and waves to the camera, soft camera zoom-in"
MODEL  = "veo"     # veo | seedance | lumen


def main():
    url = f"{BASE_URL}/clipfly/image-to-video"
    payload = {"prompt": PROMPT, "model": MODEL, "voice": "none"}

    if LOCAL_PATH and os.path.exists(LOCAL_PATH):
        with open(LOCAL_PATH, "rb") as f:
            payload["image_b64"] = base64.b64encode(f.read()).decode()
        print(f"Using local file: {LOCAL_PATH}")
    else:
        payload["image_url"] = IMAGE_URL
        print(f"Using URL: {IMAGE_URL}")

    print(f"POST {url}")
    print("Generating video... (2-5 minutes, please wait)")
    r = requests.post(url, json=payload, timeout=900)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Video URL:", data["url"])


if __name__ == "__main__":
    main()
