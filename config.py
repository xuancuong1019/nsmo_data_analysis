"""Hằng số toàn cục của đồ án."""
from pathlib import Path

START_DATE = "2022-01-01"
END_DATE = "2025-12-31"
TEST_YEAR = 2025
TARGET = "peak_mw"
KEY_COLS = ["date", "region"]  # luôn có trong ABT: chia theo năm, chẩn đoán theo vùng

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = ROOT / "data" / "cache"
INTERIM_DIR = ROOT / "data" / "interim"
PROCESSED_DIR = ROOT / "data" / "processed"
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
NSMO_FIELDS = {  # tên cột trong load_raw -> khóa trong JSON của API, dùng khi dựng bảng lúc tải
    "timestamp": "thoiGian", "north": "congSuatMB", "central": "congSuatMT",
    "south": "congSuatMN", "system": "congSuatHT",
}
NSMO_CERT = ROOT / "_.nsmo.vn.crt"  # dùng nếu file tồn tại, không thì xác thực mặc định

OPENMETEO_URL = "https://archive-api.open-meteo.com/v1/archive"
OPENMETEO_MODEL = "era5"
OPENMETEO_TZ = "Asia/Ho_Chi_Minh"

WEATHER_VARS = [
    "temperature_2m", "apparent_temperature", "relative_humidity_2m", "rain",
    "cloud_cover", "shortwave_radiation", "wind_speed_10m",
]
WEATHER_POINTS = {  # vùng -> [(điểm, vĩ độ, kinh độ)]
    "north": [("Ha_Noi", 21.03, 105.85), ("Hai_Phong", 20.84, 106.69), ("Bac_Ninh", 21.19, 106.08),
            ("Quang_Ninh", 20.97, 107.04), ("Thai_Nguyen", 21.59, 105.84)],
    "central": [("Da_Nang", 16.05, 108.20), ("Hue", 16.46, 107.59), ("Quy_Nhon", 13.78, 109.22),
              ("Nha_Trang", 12.24, 109.20), ("Buon_Ma_Thuot", 12.67, 108.05)],
    "south": [("TP_HCM", 10.82, 106.63), ("Bien_Hoa", 10.94, 106.82), ("Binh_Duong", 10.98, 106.65),
            ("Can_Tho", 10.05, 105.75), ("Vung_Tau", 10.35, 107.08)],
}

HOLIDAY_CAP = 3
TET_CAP = 5

REGIONS = ["north", "central", "south"]

# TODO D5.1: điền sau EDA Section B (tên cột trong daily_region.csv)
FEATURES_NUM = []   # biến số, chỉ chuẩn hóa
FEATURES_POLY = []  # biến số, chuẩn hóa + mở rộng đa thức (không lặp lại trong FEATURES_NUM)
FEATURES_CAT = []   # biến phân loại, One-Hot
