from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List
from urllib.parse import urljoin

from bs4 import BeautifulSoup

SHOP_HREF_RE = re.compile(r"^/[a-z0-9\-]+/$")


@dataclass(frozen=True)
class CategoryParser:
    base_url: str = "https://www.prospektmaschine.de"

    def parse_shop_candidates(self, html: str) -> List[str]:
        soup = BeautifulSoup(html, "lxml")
        main = soup.find("main") or soup

        candidates: List[str] = []
        for a in main.select('a[href^="/"]'):
            href = (a.get("href") or "").strip()
            if not href:
                continue

            if not SHOP_HREF_RE.match(href):
                continue

            # vyradiť známe ne-shop routy/kategórie
            if href in (
                "/hypermarkte/", "/supermarkte/", "/discounter/", "/drogerien/",
                "/angebote/", "/handzettel/", "/prospekt/"
            ):
                continue

            candidates.append(urljoin(self.base_url, href))

        return self._uniq_keep_order(candidates)

    @staticmethod
    def _uniq_keep_order(urls: List[str]) -> List[str]:
        seen = set()
        out: List[str] = []
        for u in urls:
            if u in seen:
                continue
            seen.add(u)
            out.append(u)
        return out
