import requests
import time
import random


def generate_random_ip():
    return ".".join(map(str, (random.randint(1, 254) for _ in range(4))))


def shortlink(linkhasil):
    url = "https://spoo.me/api/v1/shorten"
    random_ip = generate_random_ip()
    headers = {
        "content-type": "application/json; charset=utf-8",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/4.12.0",
        "X-Forwarded-For": random_ip,
        "X-Real-IP": random_ip,
        "Client-IP": random_ip,
    }
    payload = {"long_url": linkhasil}
    for attempt in range(5):
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=15)
            try:
                data = response.json()
            except ValueError:
                time.sleep(2)
                continue
            short_url = data.get("short_url")
            if short_url and "spoo.me" in short_url:
                return short_url
        except requests.exceptions.RequestException:
            time.sleep(2)
    raise Exception("Gagal membuat shortlink untuk unduhan (Server Spoo.me Error).")
