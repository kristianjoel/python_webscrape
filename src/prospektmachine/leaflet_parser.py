from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Tuple

from bs4 import BeautifulSoup


DATE_RANGE_RE = re.compile(r"(\d{2}\.\d{2}\.\d{4}).*?(\d{2}\.\d{2}\.\d{4})")


def de_to_iso(d: str) -> str:
    dd, mm, yyyy = d.split(".")
    return f"{yyyy}-{mm}-{dd}"


def extract_date_range(text: str) -> Optional[Tuple[str, str]]:
    m = DATE_RANGE_RE.search(text)
    if not m:
        return None
    return de_to_iso(m.group(1)), de_to_iso(m.group(2))


@dataclass(frozen=True)
class LeafletDetail:
    shop_name: str
    title: str
    thumbnail: str
    valid_from: str
    valid_to: str
    parsed_time: str


@dataclass(frozen=True)
class LeafletParser:
    """
    Parses leaflet detail page:
      - shop_name, title from H1
      - valid_from/to from page text (dd.mm.yyyy range)
      - thumbnail from embedded scripts (preferred) or images/meta
    """

    def parse(self, html: str) -> Optional[LeafletDetail]:
        soup = BeautifulSoup(html, "lxml")

        # 1) H1: shop + title
        h1 = soup.find("h1")
        h1_text = h1.get_text(" ", strip=True) if h1 else ""

        shop_name = self._shop_from_h1(h1_text) or "Unknown"
        title = self._title_from_h1(h1_text) or "Prospekt"

        # 2) Dates
        text = soup.get_text("\n", strip=True)
        rng = extract_date_range(text)
        if not rng:
            return None
        valid_from, valid_to = rng

        # 3) Thumbnail
        thumbnail = self._thumbnail_from_scripts(soup)

        if not thumbnail:
            thumbnail = self._thumbnail_from_images(soup)

        if not thumbnail:
            og = soup.select_one('meta[property="og:image"]')
            thumbnail = (og.get("content") if og else "") or ""

        thumbnail = self._clean_thumbnail(thumbnail)
        if not thumbnail:
            return None

        parsed_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return LeafletDetail(
            shop_name=shop_name,
            title=title,
            thumbnail=thumbnail,
            valid_from=valid_from,
            valid_to=valid_to,
            parsed_time=parsed_time,
        )

    def _shop_from_h1(self, h1_text: str) -> Optional[str]:
        # Example: "HERKULES Prospekt ..." => "HERKULES"
        m = re.match(r"^(.*?)\s+Prospekt\b", h1_text, flags=re.IGNORECASE)
        return m.group(1).strip() if m else None

    def _title_from_h1(self, h1_text: str) -> Optional[str]:
        # Example: "... > Prospekt" => "Prospekt"
        if ">" in h1_text:
            t = h1_text.split(">", 1)[1].strip()
            return t or None
        return None

    def _clean_thumbnail(self, url: str) -> str:
        if not url:
            return ""
        low = url.lower()

        # placeholders / icons / logos
        if "loader.svg" in low:
            return ""
        if low.endswith(".svg"):
            return ""
        if "/logo." in low or "logo.png" in low or "logo.webp" in low:
            return ""

        return url

    def _thumbnail_from_scripts(self, soup: BeautifulSoup) -> str:
        """
        Prefer a real first-page leaflet image URL from embedded scripts.
        We search for URLs ending with /0.(jpg|jpeg|png|webp).
        """
        for sc in soup.find_all("script"):
            txt = sc.string or ""
            if not txt:
                continue

            # quick filter to skip irrelevant scripts
            low = txt.lower()
            if "0.jpg" not in low and "0.webp" not in low and "0.png" not in low and "0.jpeg" not in low:
                continue

            # extract first-page image URL
            m = re.search(
                r"(https?://[^\s\"']+?/0\.(?:jpg|jpeg|png|webp))",
                txt,
                flags=re.IGNORECASE,
            )
            if m:
                return m.group(1)

        return ""

    def _thumbnail_from_images(self, soup: BeautifulSoup) -> str:
        """
        Fallback: check <img src>. Prefer /0.xxx. Avoid logo/placeholder.
        """
        # prefer /0.xxx
        for img in soup.select("img[src]"):
            src = (img.get("src") or "").strip()
            if not src:
                continue
            if self._clean_thumbnail(src) != src:
                continue
            if re.search(r"/0\.(jpg|jpeg|png|webp)$", src, re.IGNORECASE):
                return src

        # any other non-logo image
        for img in soup.select("img[src]"):
            src = (img.get("src") or "").strip()
            if not src:
                continue
            if self._clean_thumbnail(src) != src:
                continue
            return src

        return ""
