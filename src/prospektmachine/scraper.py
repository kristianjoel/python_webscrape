from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Set

from .http import HttpClient
from .category_parser import CategoryParser
from .shop_parser import ShopParser
from .leaflet_parser import LeafletParser
from .models import Leaflet


@dataclass(frozen=True)
class ScraperConfig:
    category_url: str = "https://www.prospektmaschine.de/hypermarkte/"
    max_leaflets_per_shop: Optional[int] = None


class ProspektScraper:
    def __init__(self, http: HttpClient, config: Optional[ScraperConfig] = None) -> None:
        self.http = http
        self.config = config or ScraperConfig()
        self.category_parser = CategoryParser()
        self.shop_parser = ShopParser()
        self.leaflet_parser = LeafletParser()

    def run(self) -> List[Leaflet]:
        cat_html = self.http.get_text(self.config.category_url)
        shop_urls = self.category_parser.parse_shop_candidates(cat_html)

        out: List[Leaflet] = []
        seen_leaflet_urls: Set[str] = set()

        for shop_url in shop_urls:
            try:
                shop_html = self.http.get_text(shop_url)
            except Exception:
                continue

            leaflet_urls = self.shop_parser.parse_leaflet_urls(shop_html)
            if self.config.max_leaflets_per_shop is not None:
                leaflet_urls = leaflet_urls[: self.config.max_leaflets_per_shop]

            for leaflet_url in leaflet_urls:
                if leaflet_url in seen_leaflet_urls:
                    continue
                seen_leaflet_urls.add(leaflet_url)

                try:
                    leaflet_html = self.http.get_text(leaflet_url)
                except Exception:
                    continue

                detail = self.leaflet_parser.parse(leaflet_html)
                if not detail:
                    continue

                out.append(
                    Leaflet(
                        title=detail.title,
                        thumbnail=detail.thumbnail,
                        shop_name=detail.shop_name,
                        valid_from=detail.valid_from,
                        valid_to=detail.valid_to,
                        parsed_time=detail.parsed_time,
                    )
                )

        return out
