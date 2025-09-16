from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Iterable, List, Optional

import feedparser
from bs4 import BeautifulSoup
from html2text import HTML2Text


@dataclass
class FeedItem:
    source_name: str
    guid: str
    title: str
    link: str
    published: Optional[dt.datetime]
    summary_text: str
    image_url: Optional[str]


def _html_to_text(html: str) -> str:
    converter = HTML2Text()
    converter.ignore_images = True
    converter.ignore_links = True
    converter.skip_internal_links = True
    converter.body_width = 0
    return converter.handle(html or "").strip()


def _extract_image_url(entry) -> Optional[str]:
    # Try media thumbnails or content
    if "media_thumbnail" in entry:
        thumbs = entry["media_thumbnail"]
        if isinstance(thumbs, list) and thumbs:
            url = thumbs[0].get("url")
            if url:
                return url
    if "media_content" in entry:
        media = entry["media_content"]
        if isinstance(media, list) and media:
            url = media[0].get("url")
            if url:
                return url

    # Fallback: look into summary/detail for <img>
    html = entry.get("summary", "") or entry.get("content", [{}])[0].get("value", "")
    soup = BeautifulSoup(html, "html.parser")
    img = soup.find("img")
    if img and img.get("src"):
        return img.get("src")
    return None


def parse_feed(source_name: str, url: str) -> List[FeedItem]:
    parsed = feedparser.parse(url)
    items: List[FeedItem] = []
    for e in parsed.entries:
        guid = (
            getattr(e, "id", None)
            or getattr(e, "guid", None)
            or getattr(e, "link", None)
            or f"{source_name}:{getattr(e, 'title', '')}"
        )
        title = getattr(e, "title", "").strip()
        link = getattr(e, "link", "").strip()

        published_dt: Optional[dt.datetime] = None
        if getattr(e, "published_parsed", None):
            published_dt = dt.datetime.fromtimestamp(
                dt.datetime(*e.published_parsed[:6]).timestamp(), tz=dt.timezone.utc
            )
        elif getattr(e, "updated_parsed", None):
            published_dt = dt.datetime.fromtimestamp(
                dt.datetime(*e.updated_parsed[:6]).timestamp(), tz=dt.timezone.utc
            )

        summary_html = getattr(e, "summary", "")
        if not summary_html and getattr(e, "content", None):
            # Some feeds place body in content[0].value
            content = e.content[0]
            summary_html = getattr(content, "value", "")

        summary_text = _html_to_text(summary_html)
        image_url = _extract_image_url(e)

        items.append(
            FeedItem(
                source_name=source_name,
                guid=str(guid),
                title=title,
                link=link,
                published=published_dt,
                summary_text=summary_text,
                image_url=image_url,
            )
        )
    return items


def gather_from_sources(sources: Iterable[dict]) -> List[FeedItem]:
    all_items: List[FeedItem] = []
    for src in sources:
        name = src["name"]
        url = src["url"]
        try:
            items = parse_feed(name, url)
            all_items.extend(items)
        except Exception:
            # Skip problematic feeds
            continue
    # Sort newest first
    all_items.sort(key=lambda i: i.published or dt.datetime.min.replace(tzinfo=dt.timezone.utc), reverse=True)
    return all_items

