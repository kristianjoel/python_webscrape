from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict


@dataclass(frozen=True)
class Leaflet:
    title: str
    thumbnail: str
    shop_name: str
    valid_from: str
    valid_to: str
    parsed_time: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
