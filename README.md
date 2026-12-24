# weather_pkg

![test](https://github.com/Ryuhei06/weather_pkg/actions/workflows/test.yml/badge.svg)

指定した地名の現在の天気を [Open-Meteo](https://open-meteo.com/) から定期的に取得して ROS 2 トピックにパブリッシュし、降水・気温が閾値を超えたら警告ログを出す ROS 2 パッケージです。

## 動作確認環境

- ROS 2 Jazzy Jalisco
- Ubuntu 24.04
- Python 3.12（標準ライブラリのみ使用。追加の Python ライブラリは不要）
- インターネット接続（Open-Meteo API へのアクセスに使用）

ROS 2 パッケージのインストール方法は規格化されているため、ここでは省略します。

## パッケージ構成

| パッケージ | 役割 |
| --- | --- |
| `weather_msgs` | 独自メッセージ型 `Weather` を定義するインターフェースパッケージ |
| `weather_pkg` | `weather_publisher` / `weather_subscriber` ノードを提供する実装パッケージ |

## トピック

### `/weather` (`weather_msgs/msg/Weather`)

- Publisher: `weather_publisher`
- Subscriber: `weather_subscriber`

| フィールド | 型 | 説明 |
| --- | --- | --- |
| `location` | string | 問い合わせた地名（入力値） |
| `resolved_name` | string | ジオコーディングで解決された正式地名 |
| `latitude` | float64 | 緯度 |
| `longitude` | float64 | 経度 |
| `temperature` | float64 | 気温 [°C] |
| `precipitation` | float64 | 直近の降水量 [mm] |
| `weather_code` | int32 | WMO Weather interpretation code |
| `condition` | string | `weather_code` を日本語に変換した天気概況 |
| `updated_at` | string | 取得時刻（ISO8601, UTC） |

## ノードの仕様

### `weather_publisher`

指定した地名の現在の天気を Open-Meteo API から取得し、`/weather` トピックにパブリッシュします。地名は標準入力ではなく ROS 2 パラメータで指定します。起動直後に1回取得してパブリッシュし、その後は `interval_sec` 秒ごとに取得します。

```bash
$ ros2 run weather_pkg weather_publisher --ros-args -p location:=Tokyo -p interval_sec:=600.0
```

| パラメータ | デフォルト | 説明 |
| --- | --- | --- |
| `location` | `Tokyo` | 天気を取得する地名 |
| `interval_sec` | `600.0` | 取得間隔 [秒] |

### `weather_subscriber`

`/weather` トピックを購読し、降水量・気温が閾値を超えたら警告ログ（`WARN` レベル）を出します。

```bash
$ ros2 run weather_pkg weather_subscriber --ros-args -p rain_threshold_mm:=0.1 -p hot_threshold_c:=35.0 -p cold_threshold_c:=0.0
```

| パラメータ | デフォルト | 説明 |
| --- | --- | --- |
| `rain_threshold_mm` | `0.1` | これ以上の降水量で雨の警告 |
| `hot_threshold_c` | `35.0` | これ以上の気温で高温警告 |
| `cold_threshold_c` | `0.0` | これ以下の気温で低温警告 |

## 使い方

1. `weather_publisher` を起動（地名を指定）
2. `weather_subscriber` を起動して警告を監視
3. 必要に応じて `ros2 topic echo /weather` で中身を確認

別々のターミナルで以下を実行すると、取得した天気と警告ログが流れます。

```bash
$ ros2 run weather_pkg weather_publisher --ros-args -p location:=Sapporo -p interval_sec:=60.0
```

```bash
$ ros2 run weather_pkg weather_subscriber
```

```bash
$ ros2 topic echo /weather
```

### 実行結果の例

`weather_publisher` を実行すると、次のようなログが出ます（天気は実行時点のものなので、時間や場所によって変わります）。

```text
$ ros2 run weather_pkg weather_publisher --ros-args -p location:=Tokyo -p interval_sec:=30.0
[INFO] [1798079184.430215824] [weather_publisher]: location='Tokyo' interval_sec=30.0 で開始します
[INFO] [1798079187.620751923] [weather_publisher]: 東京都: 快晴 / 11.9°C
[INFO] [1798079217.401384905] [weather_publisher]: 東京都: 快晴 / 11.9°C
[INFO] [1798079248.992940674] [weather_publisher]: 東京都: 快晴 / 11.9°C
```

```text
$ ros2 run weather_pkg weather_publisher --ros-args -p location:=Aomori -p interval_sec:=30.0
[INFO] [1798081182.274317698] [weather_publisher]: location='Aomori' interval_sec=30.0 で開始します
[INFO] [1798081185.303741501] [weather_publisher]: 青森市: 霧雨 / 4.2°C
```

`weather_subscriber` の閾値を変更して、`weather_publisher`（`location:=Sapporo`）からのメッセージを受信したときのログ例です。未登録の WMO コードは `不明な天気コード(コード)` として表示されます。

```text
$ ros2 run weather_pkg weather_subscriber --ros-args -p cold_threshold_c:=5.0
[INFO] [1798082498.745663558] [weather_subscriber]: [札幌市] 不明な天気コード(85) 気温=0.9°C 降水=0.1mm
[WARN] [1798082498.747701679] [weather_subscriber]:  札幌市 は低温注意（0.9°C）
```

`/weather` トピックの中身は次のようになります（`location` を変えてそれぞれパブリッシュした場合の例）。

```yaml
$ ros2 topic echo /weather
location: Sapporo
resolved_name: 札幌市
latitude: 43.06667
longitude: 141.35
temperature: 1.1
precipitation: 0.03
weather_code: 71
condition: 弱い雪
updated_at: '2026-12-24T02:26:56+00:00'
---
location: Tokyo
resolved_name: 東京都
latitude: 35.6895
longitude: 139.69171
temperature: 11.9
precipitation: 0.0
weather_code: 0
condition: 快晴
updated_at: '2026-12-24T02:26:57+00:00'
---
```

## テスト

`weather_pkg/weather_logic.py` は実際のネットワーク通信を行う関数（`geocode_location` / `fetch_current_weather`）と、受け取ったデータを変換するだけの純粋関数（`weather_code_to_condition` / `parse_current_weather`）に分けてあります。GitHub Actions の CI では外部 API への依存を避けるため、純粋関数部分のみを固定データで単体テストしています。

```bash
$ colcon test --packages-select weather_pkg
$ colcon test-result --verbose
```

## データソース・利用規約

天気データおよびジオコーディングには [Open-Meteo](https://open-meteo.com/) の API を使用しています（Weather data by Open-Meteo.com）。利用規約（非商用利用の条件等）は公式サイトを確認してください。API サーバーへの負荷を避けるため、`interval_sec` は短くしすぎない値を推奨します。

## ライセンス

BSD 3-Clause License です。詳しくは [LICENSE](./LICENSE) を見てください。

Copyright (c) 2026, 奈良隆平 (Ryuhei Nara)
