"""Climate and carbon news feed service.

Uses RSS/Atom feeds with a short timeout and a static fallback so the homepage
still teaches students something when the live feed is unavailable.
"""

from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Dict, List
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

import streamlit as st

from config.settings import CLIMATE_NEWS_KEYWORDS, NEWS_FEEDS


FALLBACK_NEWS = [
    {
        "title": "Carbon dioxide traps heat and intensifies global warming",
        "source": "trackIT brief",
        "published": "Live feed unavailable",
        "link": "https://science.nasa.gov/climate-change/",
        "summary": "Human greenhouse gas emissions increase heat trapped in the atmosphere, raising risks from extreme heat, sea-level rise, and disrupted ecosystems.",
    },
    {
        "title": "Digital habits matter because electricity demand still carries emissions",
        "source": "trackIT brief",
        "published": "Live feed unavailable",
        "link": "https://www.un.org/en/climatechange/science/causes-effects-climate-change",
        "summary": "Everyday energy choices are small individually, but collective lower-carbon behavior helps reduce pressure on power systems and the planet.",
    },
]


def _clean_text(text: str = "") -> str:
    return " ".join((text or "").replace("\n", " ").split())


def _published_value(item: ET.Element) -> str:
    raw = item.findtext("pubDate") or item.findtext("{http://www.w3.org/2005/Atom}updated") or ""
    if not raw:
        return "Recently"
    try:
        return parsedate_to_datetime(raw).strftime("%b %d, %Y")
    except (TypeError, ValueError):
        return _clean_text(raw)


def _parse_feed(xml_bytes: bytes, source_name: str) -> List[Dict]:
    root = ET.fromstring(xml_bytes)
    channel_items = root.findall(".//item")
    atom_items = root.findall(".//{http://www.w3.org/2005/Atom}entry")
    items = channel_items or atom_items
    articles = []

    for item in items:
        title = _clean_text(item.findtext("title") or item.findtext("{http://www.w3.org/2005/Atom}title"))
        summary = _clean_text(
            item.findtext("description")
            or item.findtext("summary")
            or item.findtext("{http://www.w3.org/2005/Atom}summary")
        )
        link = _clean_text(item.findtext("link"))
        if not link:
            atom_link = item.find("{http://www.w3.org/2005/Atom}link")
            link = atom_link.attrib.get("href", "") if atom_link is not None else ""

        combined = f"{title} {summary}".lower()
        if not any(keyword in combined for keyword in CLIMATE_NEWS_KEYWORDS):
            continue

        articles.append(
            {
                "title": title,
                "source": source_name,
                "published": _published_value(item),
                "link": link,
                "summary": summary[:190] + ("..." if len(summary) > 190 else ""),
            }
        )

    return articles


@st.cache_data(ttl=1800, show_spinner=False)
def get_live_climate_news(limit: int = 4) -> List[Dict]:
    articles: List[Dict] = []
    for feed in NEWS_FEEDS:
        try:
            request = Request(
                feed["url"],
                headers={"User-Agent": "trackIT student sustainability dashboard"},
            )
            with urlopen(request, timeout=4) as response:
                articles.extend(_parse_feed(response.read(), feed["name"]))
        except Exception:
            continue

        if len(articles) >= limit:
            break

    if not articles:
        return FALLBACK_NEWS[:limit]

    return articles[:limit]


def news_last_updated_label() -> str:
    return datetime.now().strftime("%b %d, %Y %H:%M")
