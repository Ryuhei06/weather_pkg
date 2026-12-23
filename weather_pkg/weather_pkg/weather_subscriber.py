#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Ryuhei Nara
# SPDX-License-Identifier: BSD-3-Clause
"""/weather トピックを購読し、降水・気温の閾値を超えたら警告するノード。

    ros2 run weather_pkg weather_subscriber --ros-args \
        -p rain_threshold_mm:=0.5 -p hot_threshold_c:=35.0 -p cold_threshold_c:=0.0

"""

from __future__ import annotations

import rclpy
from rclpy.node import Node

from weather_msgs.msg import Weather


class WeatherSubscriber(Node):
    def __init__(self) -> None:
        super().__init__("weather_subscriber")

        self.declare_parameter("rain_threshold_mm", 0.1)

        self._rain_threshold = (
            self.get_parameter("rain_threshold_mm").get_parameter_value().double_value
        )

        self._subscription = self.create_subscription(
            Weather, "weather", self._on_weather, 10
        )

    def _on_weather(self, msg: Weather) -> None:
        self.get_logger().info(
            f"[{msg.resolved_name}] {msg.condition} "
            f"気温={msg.temperature:.1f}°C 降水={msg.precipitation:.1f}mm"
        )

        if msg.precipitation >= self._rain_threshold:
            self.get_logger().warn(f"☔ {msg.resolved_name} は雨が降っています。傘を忘れずに")


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = WeatherSubscriber()
    try:
        rclpy.spin(node)


if __name__ == "__main__":
    main()
