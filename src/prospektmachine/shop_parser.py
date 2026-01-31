from __future__ import annotations

from dataclasses import dataclass
from typing import List
from urllib.parse import urljoin

from bs4 import BeautifulSoup


@dataclass(frozen=True)
class ShopParser:
    base_url: str = "https://www.prospektmaschine.de"

    def parse_leaflet_urls(self, html: str) -> List[str]:
        soup = BeautifulSoup(html, "lxml")

        urls: List[str] = []
        for a in soup.select("a[href]"):
            href = (a.get("href") or "").strip()
            if not href:
                continue
            if "prospekt" not in href.lower():
                continue
            urls.append(urljoin(self.base_url, href))

        return self._uniq_keep_order(urls)

    @staticmethod
    def _uniq_keep_order(items: List[str]) -> List[str]:
        seen = set()
        out: List[str] = []
        for x in items:
            if x in seen:
                continue
            seen.add(x)
            out.append(x)
        return out
