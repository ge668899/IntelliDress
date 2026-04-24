"""
Data models for the wardrobe recommender.
"""

from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import List, Literal, Dict

# ----- Type aliases -----
Category = Literal["top", "bottom", "outerwear", "footwear", "accessory"]
Occasion = Literal["casual", "work", "formal", "sport"]


# ----- Garment -----
@dataclass
class Garment:
    id: int
    name: str
    category: Category
    material: str
    warmth: int
    waterproof: bool = False
    windproof: bool = False
    formality: int = 3
    color: str = "neutral"
    tags: List[str] = field(default_factory=list)
    # season values: "summer", "autumn", "winter", "spring", "all"
    seasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        d = asdict(self)
        # if "all" is present, collapse to just ["all"] to avoid confusion
        if "all" in d["seasons"] and len(d["seasons"]) > 1:
            d["seasons"] = ["all"]
        return d

    def validate(self) -> None:
        if self.category not in ("top", "bottom", "outerwear", "footwear", "accessory"):
            raise ValueError("category is invalid")
        if not (1 <= self.warmth <= 5):
            raise ValueError("warmth must be 1..5")
        if not (1 <= self.formality <= 5):
            raise ValueError("formality must be 1..5")
        if not self.name.strip():
            raise ValueError("name must be non-empty")


# ----- WeatherProfile -----
@dataclass
class WeatherProfile:
    city: str
    month: int
    temp_c: float
    rain: bool
    wind_kmh: int
    occasion: Occasion = "casual"

    def season_name(self) -> str:
        """
        Return 'summer'/'autumn'/'winter'/'spring'.

        Hemisphere handling:
        - Southern hemisphere (e.g., Australia / New Zealand):
          12-2: summer, 3-5: autumn, 6-8: winter, 9-11: spring
        - Northern hemisphere (default):
          12-2: winter, 3-5: spring, 6-8: summer, 9-11: autumn
        """
        m = int(self.month)
        city_norm = (self.city or "").strip().lower()

        # A broader set of keys to recognize southern hemisphere cities/countries
        southern_keys = (
            # Australia major cities
            "sydney", "melbourne", "brisbane", "perth", "adelaide", "hobart", "darwin", "canberra",
            # New Zealand
            "auckland", "wellington", "christchurch",
            # Countries/regions (to be safe)
            "australia", "new zealand", "nz"
        )
        southern = any(k in city_norm for k in southern_keys)

        if southern:
            # Southern hemisphere
            if m in (12, 1, 2):
                return "summer"
            if m in (3, 4, 5):
                return "autumn"
            if m in (6, 7, 8):
                return "winter"
            return "spring"
        else:
            # Northern hemisphere
            if m in (12, 1, 2):
                return "winter"
            if m in (3, 4, 5):
                return "spring"
            if m in (6, 7, 8):
                return "summer"
            return "autumn"
