"""
Demo: POST /api/clipfly/text-to-video
Generate a video from text prompt.

Body:
    prompt   (str, required)
    model    (str, optional) -> "veo" (default, 10s) | "seedance" (5s)
    ratio    (str, optional) -> "9:16" (default), "16:9", "1:1", etc.
    voice    (str, optional) -> "none" (default) or a voice id
    token    (str, optional)

Run:
    pip install requests
    python 05_clipfly_text_to_video.py

NOTE: Video generation can take 2-5 minutes.
"""
import json
import os, requests

BASE_URL = os.environ.get("API_BASE", "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")

def main():
    url = f"{BASE_URL}/clipfly/text-to-video"
    payload = {
        "prompt": "ocean waves crashing on a rocky shore at golden sunset, cinematic 4k",
        "model": "veo",
        "ratio": "16:9",
        "voice": "none",
    }
    print(f"POST {url}")
    print("Payload:", json.dumps(payload, indent=2))
    print("Generating video... (2-5 minutes, please wait)")
    r = requests.post(url, json=payload, timeout=900)
    print("Status:", r.status_code)
    data = r.json()
    print(json.dumps(data, indent=2))
    if r.ok:
        print("\n[OK] Video URL:", data["url"])

if __name__ == "__main__":
    main()
