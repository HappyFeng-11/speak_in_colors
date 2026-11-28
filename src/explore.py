"""City directory and shared website navigation."""
from base64 import b64encode
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlencode


COVER_DIR = Path(__file__).resolve().parents[1] / "assets" / "city-covers"


@dataclass(frozen=True)
class CoverStyle:
    width: int = 960
    height: int = 540
    quality: int = 82



@dataclass(frozen=True)
class Photograph:
    url: str
    rights_page: str
    credit: str
    license: str
    sha256: str
    alt: str


@dataclass(frozen=True)
class City:
    name: str
    website: str
    themes: tuple[str, ...] = ()
    state: str = "California"
    country: str = "United States"
    banner_position: str = "50% 50%"
    description: str = ""
    coverage: str = ""
    photo: Photograph | None = None
    cover_file: str = ""
    style: CoverStyle = CoverStyle()
    fallback_reason: str = "No rights-reviewed photograph selected."

    @property
    def availability(self):
        return "Available" if self.themes else "Planned"


CITIES = {
    "sf": City("San Francisco", "https://www.sf.gov/", ("People", "Environment", "Opportunity"),
               photo=Photograph(
                   "https://www.nps.gov/npgallery/GetAsset/45c2b5b6090d4296ab89007532afac9e/original.jpg",
                   "https://www.nps.gov/npgallery/AssetDetail/45c2b5b6090d4296ab89007532afac9e",
                   "U.S. National Park Service", "Public domain",
                   "85cae8ad46fc821d3c98b169e0ef0d05a392375c62cd8b123f71a3f94982a0c9",
                   "The Golden Gate Bridge from the San Francisco shore."),
               banner_position="50% 35%",
               description="Follow the city across its census tracts, from the people who live here "
                           "to the landscapes and public resources around them.",
               coverage="Census estimates, tree and park inventories, transit stops and workplace jobs.",
               cover_file="sf.webp"),
    "berkeley": City("Berkeley", "https://berkeleyca.gov/",
                    photo=Photograph(
                        "https://cdn.loc.gov/service/pnp/highsm/21300/21325v.jpg",
                        "https://www.loc.gov/item/2013631785/",
                        "Carol M. Highsmith / Library of Congress", "Public domain",
                        "4da8f857cacc2533b2ac8de8415be75aea5e6801be3c9730a02bf5fcaa04f215",
                        "Sather Gate at the University of California, Berkeley."),
                    cover_file="berkeley.webp"),
    "oakland": City("Oakland", "https://www.oaklandca.gov/",
                    photo=Photograph(
                        "https://upload.wikimedia.org/wikipedia/commons/0/06/OaklandSkyline3.jpg",
                        "https://commons.wikimedia.org/wiki/File:OaklandSkyline3.jpg",
                        "JananaBanana / Wikimedia Commons", "Public domain",
                        "d3c72f799687400f4e0a25d87e130b8a1a490c1b37bcd04fb88b6ac3248f2d03",
                        "Downtown Oakland skyline across Lake Merritt."),
                    cover_file="oakland.webp"),
}
SUMMARIES = {
    "People": "Explore the diversity, demographics, and socioeconomic characteristics of urban communities.",
    "Environment": "Explore the environmental conditions that shape urban communities.",
    "Opportunity": "Explore the distribution of public resources, employment, and urban opportunities.",
}


def primary_nav(active=""):
    links = []
    for name in ("Explore", "Research", "Open Data", "About"):
        path = name.lower().replace(" ", "_")
        current = ' aria-current="page"' if path == active else ""
        links.append(f'<a href="./{path}" target="_self"{current}>{name}</a>')
    return '<nav aria-label="Primary navigation">' + "".join(links) + "</nav>"


def city_query(city_id, selected=None, geography=None):
    params = {"city": city_id}
    if selected and geography:
        params.update(tract=selected, boundary=geography)
    return escape(urlencode(params))


def theme_links(city_id, active=None, selected=None, geography=None):
    query = city_query(city_id, selected, geography)
    links = []
    for theme in CITIES[city_id].themes:
        current = ' aria-current="page"' if theme == active else ""
        path = theme.lower()
        links.append(f'<a class="theme-link" style="--accent:var(--{path})" '
                     f'href="./{path}?{query}" target="_self"{current}>{theme}</a>')
    return '<nav class="theme-links" aria-label="Research themes">' + "".join(links) + "</nav>"

def city_image(city):
    if not city.photo or not city.cover_file:
        return ""
    image = COVER_DIR / city.cover_file
    if not image.is_file():
        return ""
    content = b64encode(image.read_bytes()).decode("ascii")
    return f'<img src="data:image/webp;base64,{content}" alt="{escape(city.photo.alt)}">'
