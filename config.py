"""Hằng số toàn cục của đồ án."""

from pathlib import Path

START_DATE = "2022-01-01"
END_DATE = "2025-12-31"
TEST_YEAR = 2025
SPLITS = ("train", "test")  # train: các năm < TEST_YEAR; test: TEST_YEAR
TARGET = "peak_mw"
KEY_COLS = ["date", "region"]  # luôn có trong ABT
REGIONS = ["north", "central", "south"]
RANDOM_STATE = 42  # cố định cho RandomForest, GradientBoosting

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
CACHE_DIR = ROOT / "data" / "cache"
INTERIM_DIR = ROOT / "data" / "interim"  # interim/{train,test}/
PROCESSED_DIR = ROOT / "data" / "processed"  # processed/{train,test}/
MODEL_DIR = ROOT / "models"

LOAD_RAW = RAW_DIR / "load_raw.csv"
WEATHER_RAW = RAW_DIR / "weather_raw.csv"
CALENDAR_RAW = RAW_DIR / "calendar_raw.csv"

# Gọi API: thử lại, chờ khi bị giới hạn tốc độ (429), giãn cách giữa các
# lần gọi thật để không bị chặn
REQUEST_RETRIES = 3
RATE_LIMIT_WAIT = 70  # giây
REQUEST_PAUSE = 0.7  # giây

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

# Số ngày tối đa tính khoảng cách tới ngày nghỉ gần nhất (EDA mục 5: cận
# Tết ảnh hưởng 4-5 ngày, cận lễ chỉ 1 ngày)
HOLIDAY_CAP = 3
TET_CAP = 5

# Ngưỡng dùng trong tiền xử lý và EDA
MIN_LOAD_MW = 0.1  # phụ tải thật phải > 0; mốc 0 là lỗi (main mục 2)
INTERP_LIMIT = 4  # 4 mốc 30 phút: chỉ lấp khuyết tối đa 2 giờ
IQR_K = 1.5  # hệ số ngoại lệ Tukey
CORR_THRESHOLD = 0.8  # |rho| trên mức này: hai biến coi như trùng thông tin
LOW_VAR = 0.01  # phương sai min-max dưới mức này: gần như hằng số
T_BIN_STEP = 2  # độ rộng khoảng nhiệt độ ở EDA (°C)
DEGREES = range(1, 9)  # bậc đa thức thử cho t_max

# Bộ đặc trưng chốt từ EDA mục 12; mỗi nhóm có cách biến đổi riêng
FEATURES = {
    # liên tục/thứ bậc: StandardScaler
    "num": [
        "t_range",
        "rh_min",
        "rad_sum",
        "rain_hours",
        "cloud_mean",
        "wind_mean",
        "days_before_tet",
        "days_after_tet",
        "year_idx",
        "doy_sin",
        "doy_cos",
        "doy_sin2",
        "doy_cos2",
    ],
    "bin": ["is_holiday", "is_near_holiday", "is_tet"],  # cờ 0/1: giữ nguyên
    "poly": ["t_max"],  # StandardScaler + mở rộng đa thức
    "cat": ["weekday"],  # One-Hot
}
ALL_FEATURES = [c for cols in FEATURES.values() for c in cols]

# Nhóm cột cho ablation (xu hướng, mùa vụ luôn được giữ)
WEATHER_FEATURES = [
    "t_max",
    "t_range",
    "rh_min",
    "rad_sum",
    "rain_hours",
    "cloud_mean",
    "wind_mean",
]
CALENDAR_FEATURES = [
    "weekday",
    "is_holiday",
    "is_near_holiday",
    "is_tet",
    "days_before_tet",
    "days_after_tet",
]
# Tham số thời tiết của predict_manual: đúng các cột gốc mà FEATURES cần
# (t_range = t_max - t_min nên cần t_min)
WEATHER_INPUTS = [
    "t_max",
    "t_min",
    "rh_min",
    "rad_sum",
    "rain_hours",
    "cloud_mean",
    "wind_mean",
]
