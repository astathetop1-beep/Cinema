import json
import os
import sys
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

URL = "https://cfc.scenecinemas.com/home"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"


def main():
    headers = {"User-Agent": "Mozilla/5.0"}
    html = requests.get(URL, timeout=20, headers=headers).text
    soup = BeautifulSoup(html, "html.parser")

    movies = {}
    for a in soup.select('a[href*="/movie-details/"]'):
        name = a.get("title") or a.get_text(strip=True)
        href = a.get("href")
        if name and href:
            movies[href] = name

    print("لقيت", len(movies), "فيلم")
    if not movies:
        sys.exit("مفيش أفلام اتقرأت")

    if os.path.exists(FILE):
        with open(FILE, "r", encoding="utf-8") as f:
            seen = set(json.load(f))
    else:
        seen = None

    if seen is not None:
        for href in movies.keys() - seen:
            full_url = urljoin(URL, href)
            message = f"فيلم جديد نزل: {movies[href]}\n{full_url}"
            requests.get(
                f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                params={"chat_id": CHAT_ID, "text": message},
                timeout=20,
            )

    base_seen = seen or set()
    updated_seen = sorted(base_seen | set(movies.keys()))
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(updated_seen, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
