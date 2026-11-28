"""Run offline cover builds and opt-in municipal photo discovery."""
import argparse
from dataclasses import asdict
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

from PIL import Image, ImageOps
import requests

from src.explore import CITIES, COVER_DIR

AGENT = "SpeakInColors-Covers/1.0"


def fetch(url, limit):
    with requests.get(url, headers={"User-Agent": AGENT}, stream=True, timeout=(5, 20),
                      allow_redirects=False) as response:
        if response.status_code != 200:
            raise ValueError(f"Source returned HTTP {response.status_code}")
        body = bytearray()
        for chunk in response.iter_content(65536):
            body.extend(chunk)
            if len(body) > limit:
                raise ValueError("Source exceeds size limit")
        return bytes(body)


class Candidates(HTMLParser):
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.images = []
        self.galleries = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "a":
            path = urljoin(self.url, data.get("href") or "")
            if urlsplit(path).netloc == urlsplit(self.url).netloc and re.search(
                    r"photo[-_/]?gallery|photogallery|image[-_/]?library", path, re.I):
                self.galleries.append(path)
        if tag == "img" or (tag == "meta" and data.get("property") == "og:image"):
            raw = data.get("src") or data.get("data-src") or data.get("content")
            if raw and not re.search(r"logo|icon|avatar|headshot|portrait|profile|fill-120x120|banner[-_]ad|\.svg", str(data), re.I):
                path = urljoin(self.url, raw)
                if urlsplit(path).scheme == "https":
                    self.images.append(path)


def discover(city):
    robots_url = urljoin(city.website, "/robots.txt")
    parser = RobotFileParser()
    try:
        parser.parse(fetch(robots_url, 512_000).decode().splitlines())
        queue = [city.website]
        for page in queue:
            if not parser.can_fetch(AGENT, page):
                print(f"Discovery disallowed: {page}")
                continue
            parsed = Candidates(page)
            parsed.feed(fetch(page, 3_000_000).decode(errors="replace"))
            print(page, *dict.fromkeys(parsed.images), sep="\n")
            if page == city.website:
                queue.extend(list(dict.fromkeys(parsed.galleries))[:3])
    except (requests.RequestException, ValueError) as error:
        print(f"Municipal discovery unavailable: {error}")
    print("Candidates require visual and item-level rights review before selection.")


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(data)
    Path(temp.name).replace(path)


def build(city, refresh=False, root=COVER_DIR):
    photo = city.photo
    if not photo or not city.cover_file:
        return city.fallback_reason
    if not (photo.credit and photo.rights_page.startswith("https://") and
            photo.license in {"Public domain", "CC0-1.0", "CC-BY-4.0"}):
        raise ValueError("Missing or unsupported reuse permission")
    output = root / city.cover_file
    if output.is_file() and not refresh:
        return "Existing cover retained."
    cache = root / "sources" / (photo.sha256 + ".jpg")
    source = cache.read_bytes() if cache.exists() else fetch(photo.url, 20_000_000)
    if sha256(source).hexdigest() != photo.sha256:
        raise ValueError("Source differs from the rights-reviewed photograph")
    with Image.open(BytesIO(source)) as original:
        if original.width * original.height > 40_000_000:
            raise ValueError("Unsupported image size")
        upright = ImageOps.exif_transpose(original).convert("RGB")
        cover = ImageOps.fit(upright, (city.style.width, city.style.height), Image.Resampling.LANCZOS)
        profile = original.info.get("icc_profile", b"")
    encoded = BytesIO()
    cover.save(encoded, format="WEBP", quality=city.style.quality, method=6, icc_profile=profile)
    if not cache.exists():
        atomic_write(cache, source)
    atomic_write(output, encoded.getvalue())
    return "Generated " + output.name


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("city", choices=CITIES)
    cli.add_argument("--discover", action="store_true")
    cli.add_argument("--refresh", action="store_true")
    args = cli.parse_args()
    city = CITIES[args.city]
    if args.discover or not city.photo:
        discover(city)
    if not args.discover:
        print(build(city, args.refresh))
    else:
        print(json.dumps(asdict(city), indent=2))


if __name__ == "__main__":
    main()
