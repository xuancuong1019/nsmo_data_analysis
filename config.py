"""Hằng số toàn cục của đồ án."""

from pathlib import Path

START_DATE = "2022-01-01"
END_DATE = "2025-12-31"
TEST_YEAR = 2025
SPLITS = ("train", "test")  # train: các năm < TEST_YEAR; test: TEST_YEAR
TARGET = "peak_mw"
KEY_COLS = ["date", "region"]  # luôn có trong ABT

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = ROOT / "data" / "cache"
INTERIM_DIR = ROOT / "data" / "interim"  # interim/{train,test}/
PROCESSED_DIR = ROOT / "data" / "processed"  # processed/{train,test}/
MODEL_DIR = ROOT / "models"

LOAD_RAW = RAW_DIR / "load_raw.csv"
WEATHER_RAW = RAW_DIR / "weather_raw.csv"
CALENDAR_RAW = RAW_DIR / "calendar_raw.csv"

NSMO_URL = "https://www.nsmo.vn/api/services/app/Pages/GetChartPhuTaiVM"
NSMO_HEADERS = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Content-Type": "application/json; charset=utf-8",
    "User-Agent": "Mozilla/5.0",
}
# Tên cột trong load_raw -> khóa trong JSON của API
NSMO_FIELDS = {
    "timestamp": "thoiGian",
    "north": "congSuatMB",
    "central": "congSuatMT",
    "south": "congSuatMN",
    "system": "congSuatHT",
}
# Dùng nếu file tồn tại, không thì xác thực mặc định
NSMO_CERT = ROOT / "_.nsmo.vn.crt"

OPENMETEO_URL = "https://archive-api.open-meteo.com/v1/archive"
OPENMETEO_MODEL = "era5"
OPENMETEO_TZ = "Asia/Ho_Chi_Minh"

WEATHER_VARS = [
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "rain",
    "cloud_cover",
    "shortwave_radiation",
    "wind_speed_10m",
]
# vùng -> [(điểm, vĩ độ, kinh độ)]
WEATHER_POINTS = {
    "north": [
        ("Ha_Noi", 21.03, 105.85),
        ("Hai_Phong", 20.84, 106.69),
        ("Bac_Ninh", 21.19, 106.08),
        ("Quang_Ninh", 20.97, 107.04),
        ("Thai_Nguyen", 21.59, 105.84),
    ],
    "central": [
        ("Da_Nang", 16.05, 108.20),
        ("Hue", 16.46, 107.59),
        ("Quy_Nhon", 13.78, 109.22),
        ("Nha_Trang", 12.24, 109.20),
        ("Buon_Ma_Thuot", 12.67, 108.05),
    ],
    "south": [
        ("TP_HCM", 10.82, 106.63),
        ("Bien_Hoa", 10.94, 106.82),
        ("Binh_Duong", 10.98, 106.65),
        ("Can_Tho", 10.05, 105.75),
        ("Vung_Tau", 10.35, 107.08),
    ],
}

HOLIDAY_CAP = 3
TET_CAP = 5

REGIONS = ["north", "central", "south"]

# D3.1 (bản nháp từ EDA A; chọn lại sau khi xem EDA B): tên cột trong
# daily_region.csv. Tương tác vùng x t_max chỉ giữ north, south vì
# t_max_north + t_max_central + t_max_south = t_max (cộng tuyến hoàn toàn);
# central là mốc so sánh, trùng với vùng One-Hot bỏ đi.
FEATURES_NUM = [  # biến số, chỉ chuẩn hóa
    "t_range",
    "rh_min",
    "rad_sum",
    "rain_hours",
    "cloud_mean",
    "wind_mean",
    "is_tet",
    "is_holiday",
    "is_near_holiday",
    "days_before_tet",
    "days_after_tet",
    "year_idx",
    "doy_sin",
    "doy_cos",
    "t_max_north",
    "t_max_south",
]
# biến số, chuẩn hóa + mở rộng đa thức (không lặp lại trong FEATURES_NUM)
FEATURES_POLY = ["t_max"]
FEATURES_CAT = ["region", "weekday"]  # biến phân loại, One-Hot
ALL_FEATURES = FEATURES_NUM + FEATURES_POLY + FEATURES_CAT
