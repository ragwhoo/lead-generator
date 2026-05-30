import json
from typing import Optional
import requests

IPAPI_URL = "https://ipapi.co/json/"


def detect_location() -> dict:
    try:
        resp = requests.get(IPAPI_URL, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "city": data.get("city", ""),
                "loc": f"{data.get('latitude', '')},{data.get('longitude', '')}",
            }
    except (requests.RequestException, json.JSONDecodeError, ValueError):
        pass
    return {"city": "", "loc": ""}


def geocode_city(city_name: str) -> Optional[str]:
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city_name, "format": "json", "limit": 1},
            headers={"User-Agent": "gmap-scraper/1.0"},
            timeout=5,
        )
        if resp.status_code == 200:
            data = resp.json()
            if data:
                return f"{data[0]['lat']},{data[0]['lon']}"
    except (requests.RequestException, json.JSONDecodeError, ValueError, IndexError):
        pass
    return None
