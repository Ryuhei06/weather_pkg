# SPDX-FileCopyrightText: 2026 奈良隆平 (Ryuhei Nara)
# SPDX-License-Identifier: BSD-3-Clause
"""Open-Meteo API とのやり取り・データ変換をまとめたモジュール。

rclpy に依存しない純粋な関数だけを集めることで、ROS 2 を起動しなくても
pytest で単体テストできるようにしている。
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO Weather interpretation code (WW) -> 日本語の概況
# https://open-meteo.com/en/docs を参照
_WEATHER_CODE_TABLE: dict[int, str] = {
    0: "快晴",
    1: "ほぼ快晴",
    2: "一部曇り",
    3: "曇り",
    45: "霧",
    48: "着氷性の霧",
    51: "弱い霧雨",
    53: "霧雨",
    55: "強い霧雨",
    61: "弱い雨",
    63: "雨",
    65: "強い雨",
    71: "弱い雪",
    73: "雪",
    75: "強い雪",
    80: "弱いにわか雨",
    81: "にわか雨",
    82: "激しいにわか雨",
    95: "雷雨",
    96: "雷雨（ひょうを伴う）",
    99: "雷雨（激しいひょうを伴う）",
}


def weather_code_to_condition(code: int) -> str:
    """WMO Weather interpretation codeを日本語の概況文字列に変換する。"""
    return _WEATHER_CODE_TABLE.get(int(code), f"不明な天気コード({code})")

class WeatherLookupError(RuntimeError):
    """地名解決やAPI呼び出しに失敗したときの例外。"""


def geocode_location(location: str, timeout: float = 5.0) -> dict[str, Any]:
    """地名から緯度経度を取得する（Open-Meteo Geocoding API）。

    戻り値: {"name": str, "latitude": float, "longitude": float}
    """
    query = urllib.parse.urlencode(
        {"name": location, "count": 1, "language": "ja", "format": "json"}
    )
    url = f"{GEOCODING_URL}?{query}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - 外部APIの失敗を一箇所にまとめる
        raise WeatherLookupError(f"ジオコーディングに失敗しました: {exc}") from exc

    results = payload.get("results") or []
    if not results:
        raise WeatherLookupError(f"地名 '{location}' が見つかりませんでした")

    top = results[0]
    return {
        "name": top.get("name", location),
        "latitude": float(top["latitude"]),
        "longitude": float(top["longitude"]),
    }

def fetch_current_weather(
    latitude: float, longitude: float, timeout: float = 5.0
) -> dict[str, Any]:
    """緯度経度から現在の気象データを取得する（Open-Meteo Forecast API）。"""
    query = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation,weather_code",
            "timezone": "UTC",
        }
    )
    url = f"{FORECAST_URL}?{query}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise WeatherLookupError(f"天気予報の取得に失敗しました: {exc}") from exc

    current = payload.get("current")
    if current is None:
        raise WeatherLookupError("APIレスポンスに 'current' が含まれていません")
    return current


def parse_current_weather(current: dict[str, Any]) -> dict[str, Any]:
    """Open-Meteo の 'current' ブロックを、メッセージ用の辞書に変換する。"""
    code = int(current["weather_code"])
    return {
        "temperature": float(current["temperature_2m"]),
        "precipitation": float(current["precipitation"]),
        "weather_code": code,
        "condition": weather_code_to_condition(code),
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def build_weather_report(location: str, timeout: float = 5.0) -> dict[str, Any]:
    """地名を受け取り、Weather.msg に詰める辞書をまとめて組み立てる。"""
    geo = geocode_location(location, timeout=timeout)
    current = fetch_current_weather(geo["latitude"], geo["longitude"], timeout=timeout)
    parsed = parse_current_weather(current)
    return {
        "location": location,
        "resolved_name": geo["name"],
        "latitude": geo["latitude"],
        "longitude": geo["longitude"],
        **parsed,

    }
