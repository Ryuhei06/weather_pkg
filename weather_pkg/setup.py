# SPDX-FileCopyrightText: 2026 奈良隆平 (Ryuhei Nara)
# SPDX-License-Identifier: BSD-3-Clause
import os
from glob import glob

from setuptools import find_packages, setup

package_name = "weather_pkg"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="奈良隆平 (Ryuhei Nara)",
    maintainer_email="your-email@example.com",
    description=(
        "指定した地名の天気予報を Open-Meteo API から定期取得してパブリッシュし、"
        "降水・気温の閾値を監視するサブスクライバーを提供するパッケージ。"
    ),
    license="BSD-3-Clause",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "weather_publisher = weather_pkg.weather_publisher:main",
            "weather_subscriber = weather_pkg.weather_subscriber:main",
        ],
    },
)
