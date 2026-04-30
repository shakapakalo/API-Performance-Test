# API Demo Scripts

VPS / kisi bhi machine pe chalane ke liye demo Python 3 scripts.

## Setup

```bash
pip install requests
```

## Base URL

Default URL har script mein:

```python
BASE_URL = os.environ.get("API_BASE",
    "https://9a6745d1-663d-41a5-aca6-c00a229f4b54-00-2mt7g1i2ef9mm.kirk.replit.dev/api")
```

Override karne ke liye:

```bash
API_BASE="https://my-host.example.com/api" python 02_clipfly_text_to_image.py
```

## Files

| # | File | Endpoint | Note |
|---|------|----------|------|
| 1 | `01_clipfly_register.py`     | `POST /clipfly/register`     | throwaway token (~5s) |
| 2 | `02_clipfly_text_to_image.py`| `POST /clipfly/text-to-image`| ~30-90s |
| 3 | `03_clipfly_image_to_image.py`| `POST /clipfly/image-to-image`| ~30-90s |
| 4 | `04_clipfly_image_combine.py`| `POST /clipfly/image-combine`| 2-5 images, ~30-120s |
| 5 | `05_clipfly_text_to_video.py`| `POST /clipfly/text-to-video`| 2-5 min |
| 6 | `06_clipfly_image_to_video.py`| `POST /clipfly/image-to-video`| 2-5 min |
| 7 | `07_geminigen_token.py`      | `POST /geminigen/token`      | ~5s |
| 8 | `08_geminigen_video.py`      | `POST /geminigen/video`      | 3-8 min, veo / grok |
| 9 | `09_short.py`                | `POST /short`                | spoo.me shortlink |

## Run

```bash
python 01_clipfly_register.py
python 02_clipfly_text_to_image.py
python 09_short.py
# ... etc
```

## Notes

- Image input scripts (`03`, `04`, `06`, `08`) accept either a public `image_url` or a local file path. Edit the constants near the top of each file to switch.
- All endpoints return JSON. Success responses contain `url` (image/video) or `short_url` / `token` depending on the endpoint.
- Pass `"token": "..."` in the payload of any clipfly/geminigen endpoint to reuse a token from `register` / `geminigen/token` (saves time).
