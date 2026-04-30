"""
Demo: POST /api/geminigen/video
GeminiGen video generation (Veo / Grok).

Body:
    prompt   (str, required)
    model    (str, optional) -> "veo_fast" (default) | "veo_lite" | "grok"
    ratio    (str, optional) -> "9:16" default
    images   (list, optional)
                - veo_fast / veo_lite: 0-2 images
                - grok: 0-3 images
    token    (str, optional)

Run:
    pip install requests
    python 08_geminigen_video.py

NOTE: Video generation can take 3-8 minutes.
"""
import base64
import json
import os
import os, requests

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

# ---- Configure these ----
PROMPT = "a cinematic shot of a robot dancing on a rooftop at night, neon lights"
MODEL  = "veo_fast"     # veo_fast | veo_lite | grok
RATIO  = "9:16"

# Optional reference images (URLs or local paths). Empty list = text-only.
IMAGE_REFS = [
    # "https://picsum.photos/seed/ref/512/512",
    # "./me.jpg",
]


def _to_image_input(item):
    if item.startswith(("http://", "https://")):
        return {"image_url": item}
    with open(item, "rb") as f:
        return {"image_b64": base64.b64encode(f.read()).decode()}


def main():
    url = f"{BASE_URL}/geminigen/video"
    payload = {"prompt": PROMPT, "model": MODEL, "ratio": RATIO}
    if IMAGE_REFS:
        payload["images"] = [_to_image_input(p) for p in IMAGE_REFS]

    print(f"POST {url}")
    print("Payload keys:", list(payload.keys()), "| images:", len(payload.get("images", [])))
    print("Generating video... (3-8 minutes, please wait)")
    r = requests.post(url, json=payload, timeout=1200)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Video URL:", data["url"])


if __name__ == "__main__":
    main()
