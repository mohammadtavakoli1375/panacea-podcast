#!/usr/bin/env python3
"""Generate feed.xml for the پاناسیا podcast from episodes.json."""

from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.dom import minidom

ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM_NS = "http://www.w3.org/2005/Atom"
CONTENT_NS = "http://purl.org/rss/1.0/modules/content/"

SITE_URL = "https://mohammadtavakoli1375.github.io/panacea-podcast"
FEED_URL = f"{SITE_URL}/feed.xml"
COVER_URL = f"{SITE_URL}/cover.jpg"

TITLE = "پاناسیا | هر قرص، یه قصه"
DESCRIPTION = (
    "پاناسیا | هر قرص، یه قصه — پادکستی درباره‌ی دارو، به زبون ساده، برای همه‌ی مردم. "
    "دکتر محمد توکلی، داروساز، در هر قسمت قصه‌ی یه دارو رو تعریف می‌کنه: "
    "تاریخچه‌ی کشفش، اینکه توی بدن چطور کار می‌کنه، و اینکه چرا هنوز مهمه."
)
AUTHOR = "دکتر محمد توکلی"
OWNER_NAME = "محمد توکلی"
OWNER_EMAIL = "mtpharma93@gmail.com"
LANGUAGE = "fa"

ET.register_namespace("itunes", ITUNES_NS)
ET.register_namespace("atom", ATOM_NS)
ET.register_namespace("content", CONTENT_NS)


def q(ns: str, tag: str) -> str:
    return f"{{{ns}}}{tag}"


def text_el(parent: ET.Element, tag: str, text: str, **attrs: str) -> ET.Element:
    el = ET.SubElement(parent, tag, attrs)
    el.text = text
    return el


def itunes(parent: ET.Element, tag: str, text: str | None = None, **attrs: str) -> ET.Element:
    el = ET.SubElement(parent, q(ITUNES_NS, tag), attrs)
    if text is not None:
        el.text = text
    return el


def rfc2822(value: str | datetime | None = None) -> str:
    if value is None:
        return format_datetime(datetime.now(timezone.utc))
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return format_datetime(value)
    # Accept already-formatted RFC 2822, or ISO-8601.
    raw = value.strip()
    if "," in raw and ("+" in raw or "GMT" in raw or "UT" in raw):
        return raw
    iso = raw.replace("Z", "+00:00")
    dt = datetime.fromisoformat(iso)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return format_datetime(dt)


def build_feed(episodes: list[dict]) -> ET.Element:
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    text_el(channel, "title", TITLE)
    text_el(channel, "link", f"{SITE_URL}/")
    text_el(channel, "description", DESCRIPTION)
    text_el(channel, "language", LANGUAGE)
    text_el(channel, "lastBuildDate", rfc2822())
    text_el(channel, "generator", "panacea-podcast/build_feed.py")
    text_el(channel, "docs", "https://www.rssboard.org/rss-specification")
    ET.SubElement(
        channel,
        q(ATOM_NS, "link"),
        {"href": FEED_URL, "rel": "self", "type": "application/rss+xml"},
    )

    itunes(channel, "author", AUTHOR)
    itunes(channel, "summary", DESCRIPTION)
    itunes(channel, "explicit", "false")
    itunes(channel, "type", "episodic")
    itunes(channel, "image", href=COVER_URL)
    cat = ET.SubElement(channel, q(ITUNES_NS, "category"), {"text": "Health & Fitness"})
    ET.SubElement(cat, q(ITUNES_NS, "category"), {"text": "Medicine"})
    owner = itunes(channel, "owner")
    itunes(owner, "name", OWNER_NAME)
    itunes(owner, "email", OWNER_EMAIL)

    image = ET.SubElement(channel, "image")
    text_el(image, "url", COVER_URL)
    text_el(image, "title", TITLE)
    text_el(image, "link", f"{SITE_URL}/")

    for ep in episodes:
        item = ET.SubElement(channel, "item")
        title = ep["title"]
        description = ep.get("description") or ""
        mp3_url = ep["mp3"] if "mp3" in ep else ep["mp3_url"]
        length = str(ep["length"] if "length" in ep else ep["length_bytes"])
        duration = str(ep["duration"])
        pub_date = rfc2822(ep["pubDate"] if "pubDate" in ep else ep["pub_date"])
        guid = str(ep.get("guid") or mp3_url)
        mime = ep.get("mime", "audio/mpeg")

        text_el(item, "title", title)
        text_el(item, "description", description)
        text_el(item, q(CONTENT_NS, "encoded"), description)
        text_el(item, "link", ep.get("link") or mp3_url)
        text_el(item, "pubDate", pub_date)
        guid_el = text_el(item, "guid", guid)
        guid_el.set("isPermaLink", ep.get("guidIsPermaLink", "false"))
        ET.SubElement(
            item,
            "enclosure",
            {"url": mp3_url, "length": length, "type": mime},
        )
        itunes(item, "author", ep.get("author") or AUTHOR)
        itunes(item, "summary", description)
        itunes(item, "duration", duration)
        itunes(item, "explicit", str(ep.get("explicit", "false")).lower())
        if ep.get("image"):
            itunes(item, "image", href=ep["image"])
        if ep.get("episode"):
            itunes(item, "episode", str(ep["episode"]))
        if ep.get("season"):
            itunes(item, "season", str(ep["season"]))
        if ep.get("episodeType"):
            itunes(item, "episodeType", ep["episodeType"])

    return rss


def prettify(root: ET.Element) -> str:
    # ElementTree may emit xmlns on children; serialize then pretty-print.
    raw = ET.tostring(root, encoding="utf-8", xml_declaration=False)
    parsed = minidom.parseString(raw)
    pretty = parsed.toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")
    # minidom adds its own declaration; keep a single UTF-8 declaration.
    if pretty.startswith("<?xml"):
        pretty = pretty.split("\n", 1)[1]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + pretty


def main() -> None:
    parser = argparse.ArgumentParser(description="Regenerate feed.xml from episodes.json")
    here = Path(__file__).resolve().parent
    parser.add_argument("--episodes", type=Path, default=here / "episodes.json")
    parser.add_argument("--output", type=Path, default=here / "feed.xml")
    args = parser.parse_args()

    episodes = json.loads(args.episodes.read_text(encoding="utf-8"))
    if not isinstance(episodes, list):
        raise SystemExit("episodes.json must be a JSON array")

    xml = prettify(build_feed(episodes))
    args.output.write_text(xml, encoding="utf-8")
    print(f"Wrote {args.output} with {len(episodes)} episode(s)")


if __name__ == "__main__":
    main()
