"""Opt-in network check of published source, attribution and website links."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def check(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": "SpeakInColors-QA/1.0"}), timeout=30) as response:
            return url, response.status
    except (HTTPError, URLError, TimeoutError) as exc:
        return url, str(exc)


if __name__ == "__main__":
    pages = [*ROOT.glob("docs/*.md"), ROOT / "views/about.py", ROOT / "views/open_data.py"]
    urls = {url for page in pages for url in re.findall(r'https://[^\s)>"\x27]+', page.read_text())
            if "{" not in url}
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check, sorted(urls)))
    for url, result in results:
        print(result, url)
    raise SystemExit(any(result != 200 for _, result in results))
