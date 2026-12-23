# SPDX-FileCopyrightText: 2026 Ryuhei Nara
# SPDX-License-Identifier: BSD-3-Clause
"""weather_logic の単体テスト。

"""

import pytest

from weather_pkg.weather_logic import (
    WeatherLookupError,
    parse_current_weather,
    weather_code_to_condition,
)


def test_weather_code_to_condition_known_code():
    assert weather_code_to_condition(0) == "快晴"


def test_weather_code_to_condition_unknown_code():
    result = weather_code_to_condition(9999)
    assert "9999" in result


def test_parse_current_weather_builds_expected_fields():
    fake_current = {
        "temperature_2m": 12.3,
    }

    parsed = parse_current_weather(fake_current)

    assert parsed["temperature"] == pytest.approx(12.3)
    assert parsed["condition"] == "一部曇り"
    assert "T" in parsed["updated_at"]




def test_weather_lookup_error_is_runtime_error():
    assert issubclass(WeatherLookupError, RuntimeError)
