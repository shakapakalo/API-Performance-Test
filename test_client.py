"""
AI Generation API - Python 3 test client
========================================

Usage:
    pip install requests
    python test_client.py <feature> [args...]

Features (har ek alag se test kar sakte hain):

  health
      Check API health.

  short <long_url>
      Shorten a URL via spoo.me

  cf-register
      Register a Clipfly throwaway account, returns a token.

  cf-t2i "<prompt>" [size_id]
      Clipfly text-to-image. size_id default 1:1.
      Sizes: 1:1, 9:16, 16:9, 3:4, 4:3, 2:3, 3:2, 21:9

  cf-i2i <image_path_or_url> "<prompt>"
      Clipfly image-to-image (single source image).

  cf-combine <img1> <img2> [img3 ...] -- "<prompt>" [size_id]
      Clipfly multi-image combination (2-5 images).

  cf-t2v "<prompt>" [model] [ratio] [voice]
      Clipfly text-to-video. model: veo (default) | seedance. ratio default 9:16.

  cf-i2v <image_path_or_url> "<prompt>" [model] [voice]
      Clipfly image-to-video. model: veo (default) | seedance | lumen.

  gg-token
      Get a GeminiGen access token.

  gg-video "<prompt>" [model] [ratio] [img1 img2 ...]
      GeminiGen video. model: veo_fast (default) | veo_lite | grok.
      Veo accepts up to 2 images, Grok up to 3.

Examples:
    python test_client.py health
    python test_client.py short https://example.com
    python test_client.py cf-t2i "a red panda drinking coffee" 1:1
    python test_client.py cf-i2i ./cat.jpg "make it pixar style"
    python test_client.py cf-t2v "ocean waves at sunset" veo 16:9
    python test_client.py gg-video "dancing robot" veo_fast 9:16 ./me.jpg
"""

import sys
import os
import json
import base64
import time
import requests

# >>>>>>>>>>>>>>> SET YOUR API BASE URL HERE <<<<<<<<<<<<<<<
# Local: http://localhost:8080 (if running directly) or http://localhost:80/api (via proxy)
# Replit dev:    https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api
# Replit prod:   https://<your-deployed-domain>/api
BASE_URL = os.environ.get(
    "API_BASE",
    "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api",
)

TIMEOUT = 600  # generation can take a few minutes


def _load_image(path_or_url):
    """Return {'image_url': url} or {'image_b64': b64} based on input."""
    if path_or_url.startswith(("http://", "https://")):
        return {"image_url": path_or_url}
    with open(path_or_url, "rb") as f:
        b = base64.b64encode(f.read()).decode("utf-8")
    return {"image_b64": b}


def _post(path, payload):
    url = f"{BASE_URL}{path}"
    print(f"-> POST {url}")
    print(f"   payload keys: {list(payload.keys())}")
    t0 = time.time()
    r = requests.post(url, json=payload, timeout=TIMEOUT)
    print(f"   {r.status_code} in {time.time()-t0:.1f}s")
    try:
        data = r.json()
    except Exception:
        print(r.text)
        return
    print(json.dumps(data, indent=2)[:2000])
    return data


def _get(path):
    url = f"{BASE_URL}{path}"
    print(f"-> GET {url}")
    r = requests.get(url, timeout=30)
    print(f"   {r.status_code}")
    try:
        print(json.dumps(r.json(), indent=2)[:1000])
    except Exception:
        print(r.text)


# ------------------ Commands ------------------

def cmd_health(_):
    _get("/healthz")


def cmd_short(args):
    if not args:
        print("Usage: short <long_url>")
        return
    _post("/short", {"url": args[0]})


def cmd_cf_register(_):
    _post("/clipfly/register", {})


def cmd_cf_t2i(args):
    if not args:
        print('Usage: cf-t2i "<prompt>" [size_id]')
        return
    payload = {"prompt": args[0]}
    if len(args) > 1:
        payload["size_id"] = args[1]
    _post("/clipfly/text-to-image", payload)


def cmd_cf_i2i(args):
    if len(args) < 2:
        print('Usage: cf-i2i <image_path_or_url> "<prompt>"')
        return
    payload = {"prompt": args[1], **_load_image(args[0])}
    _post("/clipfly/image-to-image", payload)


def cmd_cf_combine(args):
    if "--" not in args:
        print('Usage: cf-combine <img1> <img2> [img3 ...] -- "<prompt>" [size_id]')
        return
    sep = args.index("--")
    imgs, rest = args[:sep], args[sep + 1 :]
    if len(imgs) < 2 or not rest:
        print('Usage: cf-combine <img1> <img2> [img3 ...] -- "<prompt>" [size_id]')
        return
    payload = {
        "prompt": rest[0],
        "images": [_load_image(p) for p in imgs],
    }
    if len(rest) > 1:
        payload["size_id"] = rest[1]
    _post("/clipfly/image-combine", payload)


def cmd_cf_t2v(args):
    if not args:
        print('Usage: cf-t2v "<prompt>" [model] [ratio] [voice]')
        return
    payload = {"prompt": args[0]}
    if len(args) > 1:
        payload["model"] = args[1]
    if len(args) > 2:
        payload["ratio"] = args[2]
    if len(args) > 3:
        payload["voice"] = args[3]
    _post("/clipfly/text-to-video", payload)


def cmd_cf_i2v(args):
    if len(args) < 2:
        print('Usage: cf-i2v <image_path_or_url> "<prompt>" [model] [voice]')
        return
    payload = {"prompt": args[1], **_load_image(args[0])}
    if len(args) > 2:
        payload["model"] = args[2]
    if len(args) > 3:
        payload["voice"] = args[3]
    _post("/clipfly/image-to-video", payload)


def cmd_gg_token(_):
    _post("/geminigen/token", {})


def cmd_gg_video(args):
    if not args:
        print('Usage: gg-video "<prompt>" [model] [ratio] [img1 img2 ...]')
        return
    payload = {"prompt": args[0]}
    if len(args) > 1:
        payload["model"] = args[1]
    if len(args) > 2:
        payload["ratio"] = args[2]
    imgs = args[3:] if len(args) > 3 else []
    if imgs:
        payload["images"] = [_load_image(p) for p in imgs]
    _post("/geminigen/video", payload)


COMMANDS = {
    "health": cmd_health,
    "short": cmd_short,
    "cf-register": cmd_cf_register,
    "cf-t2i": cmd_cf_t2i,
    "cf-i2i": cmd_cf_i2i,
    "cf-combine": cmd_cf_combine,
    "cf-t2v": cmd_cf_t2v,
    "cf-i2v": cmd_cf_i2v,
    "gg-token": cmd_gg_token,
    "gg-video": cmd_gg_video,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        print(f"\nCurrent BASE_URL = {BASE_URL}")
        print("Override with: API_BASE=https://your-host/api python test_client.py ...")
        return
    cmd = sys.argv[1]
    fn = COMMANDS.get(cmd)
    if not fn:
        print(f"Unknown command: {cmd}")
        print(f"Available: {', '.join(COMMANDS.keys())}")
        return
    fn(sys.argv[2:])


if __name__ == "__main__":
    main()
