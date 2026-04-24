# Provides offline city climate data and Automatic Chinese-English city mapping
from typing import Dict, List, Tuple

CITY_NAME_MAP = {
    "北京": "Beijing",
    "上海": "Shanghai",
    "悉尼": "Sydney",
    "雪梨": "Sydney",
    "墨尔本": "Melbourne",
    "伦敦": "London",
    "意大利": "Italy",
    "巴黎": "Paris"
}

# (avg_temp_c, rain_probability)
CITY_CLIMATE: Dict[str, List[Tuple[float, float]]] = {
    "Sydney": [
        (23,0.38),(23,0.40),(22,0.36),(19,0.28),(16,0.23),(11,0.20),
        (12,0.19),(13,0.19),(15,0.22),(17,0.30),(20,0.36),(22,0.39)
    ],
    "Melbourne": [
        (21,0.30),(21,0.28),(19,0.27),(16,0.24),(13,0.22),(11,0.22),
        (10,0.22),(11,0.24),(13,0.26),(15,0.28),(17,0.29),(19,0.30)
    ],
    "Beijing": [
        (0,0.05),(3,0.08),(10,0.12),(18,0.20),(24,0.25),(28,0.35),
        (30,0.45),(29,0.50),(25,0.35),(18,0.20),(9,0.10),(2,0.05)
    ],
    "Shanghai": [
        (5,0.15),(8,0.20),(13,0.25),(18,0.30),(23,0.35),(27,0.40),
        (32,0.50),(32,0.45),(28,0.35),(22,0.25),(16,0.20),(9,0.15)
    ],
    "London": [
        (5,0.50),(6,0.45),(9,0.40),(11,0.40),(15,0.35),(18,0.30),
        (20,0.30),(20,0.30),(17,0.35),(13,0.40),(9,0.45),(6,0.50)
    ],
    "Italy": [
        (7,0.40),(9,0.35),(12,0.30),(16,0.25),(20,0.25),(24,0.20),
        (27,0.15),(27,0.15),(23,0.20),(18,0.25),(13,0.30),(8,0.35)
    ],
    "France": [
        (5,0.45),(6,0.40),(10,0.35),(13,0.30),(17,0.25),(21,0.25),
        (24,0.20),(24,0.20),(20,0.25),(15,0.30),(9,0.35),(6,0.40)
    ],
}
def supported_city_names():
    """
    Return all available city names (including official English names and Chinese aliases.）
    Used to prompt the user when a city is not found.
    """
    names = set(CITY_CLIMATE.keys())
    names.update(CITY_NAME_MAP.keys())
    return sorted(names)

def estimate_by_city_month(city: str, month: int) -> Tuple[float, bool]:
    """Estimate average temperature and whether it rains based on city and month.
    Raises ValueError if the city is not found, attaching a list of available cities.
    """
    if city in CITY_NAME_MAP:
        city = CITY_NAME_MAP[city]
    city = city.title()
    data = CITY_CLIMATE.get(city)
    if not data:
        raise ValueError(
            f"City not found:{city}. Available cities:{', '.join(supported_city_names())}"
        )
    avg_temp, rain_prob = data[month - 1]
    return float(avg_temp), (rain_prob > 0.33)

