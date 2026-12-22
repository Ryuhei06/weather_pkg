# SPDX-FileCopyrightText: 2026 Ryuhei Nara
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
def weather_code_to_condition(code: int) -> str:
    """WMO Weather interpretation codeを日本語の概況文字列に変換する。"""
    return _WEATHER_CODE_TABLE.get(int(code), f"不明な天気コード({code})")
