# 天気予報の1地点ぶんの観測・予報データ
string location           # 問い合わせた地点
string resolved_name      # ジオコーディングで解決された正式地名
float64 latitude          # 緯度
float64 longitude         # 経度
float64 temperature       # 気温 
float64 precipitation     # 直近の降水量 [mm]
int32 weather_code        # WMO Weather interpretation code
string condition          # weather_code を日本語に変換した天気概況
string updated_at         # 取得時刻
