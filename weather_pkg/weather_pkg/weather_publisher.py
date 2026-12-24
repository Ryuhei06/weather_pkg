#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 奈良隆平 (Ryuhei Nara)
# SPDX-License-Identifier: BSD-3-Clause
"""地名を指定して天気予報を定期的にパブリッシュするノード。

地名は標準入力ではなく、ROS 2 のパラメータ(= 引数)として渡す。

    ros2 run weather_pkg weather_publisher --ros-args -p location:=Tokyo

"""

from __future__ import annotations

import rclpy
from rclpy.node import Node

from weather_msgs.msg import Weather
from weather_pkg.weather_logic import WeatherLookupError, build_weather_report

class WeatherPublisher(Node):
    def __init__(self) -> None:
        super().__init__("weather_publisher")

        self.declare_parameter("location", "Tokyo")
        self.declare_parameter("interval_sec", 600.0)

        self._location = (
            self.get_parameter("location").get_parameter_value().string_value
        )
        interval = (
            self.get_parameter("interval_sec").get_parameter_value().double_value
        )

        self._publisher = self.create_publisher(Weather, "weather", 10)
        self._timer = self.create_timer(interval, self._on_timer)

        self.get_logger().info(
            f"location='{self._location}' interval_sec={interval} で開始します"
        )
        self._on_timer()

    def _on_timer(self) -> None:
        try:
            report = build_weather_report(self._location)
        except WeatherLookupError as exc:
            self.get_logger().error(str(exc))
            return

        msg = Weather()
        msg.location = report["location"]
        msg.resolved_name = report["resolved_name"]
        msg.latitude = report["latitude"]
        msg.longitude = report["longitude"]
        msg.temperature = report["temperature"]
        msg.precipitation = report["precipitation"]
        msg.weather_code = report["weather_code"]
        msg.condition = report["condition"]
        msg.updated_at = report["updated_at"]

        self._publisher.publish(msg)
        self.get_logger().info(
            f"{msg.resolved_name}: {msg.condition} / {msg.temperature}°C"
        )


def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = WeatherPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
