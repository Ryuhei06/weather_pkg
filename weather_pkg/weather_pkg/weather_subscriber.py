#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 奈良隆平 (Ryuhei Nara)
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
        self.declare_parameter("hot_threshold_c", 35.0)
        self.declare_parameter("cold_threshold_c", 0.0)

        self._rain_threshold = (
            self.get_parameter("rain_threshold_mm").get_parameter_value().double_value
        )
        self._hot_threshold = (
            self.get_parameter("hot_threshold_c").get_parameter_value().double_value
        )
        self._cold_threshold = (
            self.get_parameter("cold_threshold_c").get_parameter_value().double_value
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
            self.get_logger().warn(f" {msg.resolved_name} は雨が降っています。傘を忘れずに")
        if msg.temperature >= self._hot_threshold:
            self.get_logger().warn(f" {msg.resolved_name} は高温注意（{msg.temperature:.1f}°C）")
        if msg.temperature <= self._cold_threshold:
            self.get_logger().warn(f" {msg.resolved_name} は低温注意（{msg.temperature:.1f}°C）")



def main(args: list[str] | None = None) -> None:
    rclpy.init(args=args)
    node = WeatherSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
