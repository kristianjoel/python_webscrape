from __future__ import annotations

import argparse
import json
from pathlib import Path

from .http import HttpClient
from .scraper import ProspektScraper, ScraperConfig


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Prospektmaschine Hypermärkte scraper -> JSON")
    p.add_argument("-o", "--output", default="output.json", help="Output JSON file")
    p.add_argument(
        "--max-leaflets-per-shop",
        type=int,
        default=None,
        help="Limit leaflets per shop (useful for quick tests)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    http = HttpClient()
    scraper = ProspektScraper(
        http=http,
        config=ScraperConfig(max_leaflets_per_shop=args.max_leaflets_per_shop),
    )

    leaflets = scraper.run()
    data = [x.to_dict() for x in leaflets]

    out_path = Path(args.output)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wrote {len(data)} records to {out_path.resolve()}")


if __name__ == "__main__":
    main()
