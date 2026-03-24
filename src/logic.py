import re
import sys
from typing import Any, Dict, List, Optional

import requests

import config

_cached_cinemas: List[Dict[str, Any]] = []


def _extract_district(address: str) -> str:
    if not address:
        return ""
    match = re.search(r"新北市([^區市]+[區市])", address)
    if match:
        return match.group(1)
    return ""


def _normalize_cinema(entry: Dict[str, Any]) -> Dict[str, Any]:
    screens = None
    try:
        screens = int(entry.get("number", "0").replace("~", ""))
    except ValueError:
        screens = 0

    address = entry.get("address", "")
    return {
        "name": entry.get("name", "未知電影院"),
        "address": address,
        "tel": entry.get("tel", "N/A"),
        "screens": screens,
        "district": _extract_district(address),
    }


def fetch_cinemas(force_refresh: bool = False) -> List[Dict[str, Any]]:
    global _cached_cinemas
    if _cached_cinemas and not force_refresh:
        return _cached_cinemas

    try:
        response = requests.get(config.DATA_ENDPOINT, timeout=config.REQUEST_TIMEOUT)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list):
            raise TypeError("Unexpected payload type from cinema API")
        _cached_cinemas = [_normalize_cinema(item) for item in payload]
    except (requests.RequestException, ValueError, TypeError) as exc:
        sys.stderr.write(f"[cinema] Data fetch failed: {exc}\n")
        if not _cached_cinemas:
            # If no cached data, return an empty list to avoid crashes
            return []
    return _cached_cinemas


def list_cinemas(
    district: Optional[str] = None,
    min_screens: Optional[int] = None,
    keyword: Optional[str] = None,
) -> List[Dict[str, Any]]:
    cinemas = fetch_cinemas()
    result = []
    district = district or ""
    keyword = keyword or ""

    for item in cinemas:
        if district and district not in item.get("district", ""):
            continue
        if min_screens is not None and item.get("screens", 0) < min_screens:
            continue
        if keyword:
            hay = (item["name"] + item["address"]).lower()
            if keyword.lower() not in hay:
                continue
        result.append(item)
    return result


def find_cinema_by_name(name: str) -> Optional[Dict[str, Any]]:
    if not name:
        return None
    cinemas = fetch_cinemas()
    target = name.lower()
    for item in cinemas:
        if target == item["name"].lower():
            return item
    for item in cinemas:
        if target in item["name"].lower():
            return item
    return None


def top_cinemas(limit: int = config.DEFAULT_TOP_N, district: Optional[str] = None) -> List[Dict[str, Any]]:
    cinemas = list_cinemas(district=district)
    cinemas.sort(key=lambda x: x.get("screens", 0), reverse=True)
    return cinemas[:limit]


def district_summary() -> Dict[str, Dict[str, Any]]:
    cinemas = fetch_cinemas()
    summary: Dict[str, Dict[str, Any]] = {}
    for item in cinemas:
        district = item["district"] or "其他"
        entry = summary.setdefault(district, {"count": 0, "total_screens": 0, "max_screens": 0})
        entry["count"] += 1
        entry["total_screens"] += item["screens"]
        entry["max_screens"] = max(entry["max_screens"], item["screens"])
    for entry in summary.values():
        entry["avg_screens"] = round(entry["total_screens"] / entry["count"], 1) if entry["count"] else 0
    return summary


def recommend_cinemas(keyword: Optional[str] = None, district: Optional[str] = None, min_screens: int = 0) -> List[Dict[str, Any]]:
    candidates = list_cinemas(district=district, min_screens=min_screens, keyword=keyword)
    if not candidates:
        candidates = list_cinemas(min_screens=min_screens)
    candidates.sort(key=lambda x: x.get("screens", 0), reverse=True)
    return candidates[: config.DEFAULT_TOP_N]
