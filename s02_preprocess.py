"""Tiền xử lý: raw -> interim -> processed.

Luồng: (1) clean_and_split: làm sạch theo cấu trúc, nội suy mốc phụ tải
lỗi, gộp về ngày x vùng, chia train/test theo năm -> EDA mục 1-10 (chỉ
interim/train) -> (2) run: tạo đặc trưng -> EDA mục 11-12 chọn biến ->
(3) make_abt.

Không có tham số học từ dữ liệu ở bước này; biến đổi học tham số
(StandardScaler, One-Hot) nằm trong Pipeline của s03.
Quy ước: cột `date` là datetime64 không timezone, phần giờ = 00:00.
"""

import numpy as np
import pandas as pd

import config

# Giá trị không hợp lệ -> NaN, theo miền vật lý thông dụng. Dạng
# {"<bảng>": {"<cột>": (min, max)}}, đóng hai đầu, None = không chặn. 0 của
# mưa, gió, bức xạ là giá trị thật nên không bị chặn.
INVALID_RULES = {
    "load": {col: (config.MIN_LOAD_MW, None) for col in config.REGIONS},
    "weather": {
        "temperature_2m": (-50, 60),
        "apparent_temperature": (-60, 70),
        "relative_humidity_2m": (0, 100),
        "rain": (0, None),
        "cloud_cover": (0, 100),
        "shortwave_radiation": (0, 1400),  # ~ hằng số mặt trời 1361 W/m2
        "wind_speed_10m": (0, None),
    },
}


def count_positive(values):
    """Đếm số giờ có giá trị > 0 (rain_hours)."""
    return int((values > 0).sum())


# Thống kê ngày ứng viên theo cơ sở vật lý: cực trị (max/min) bắt ngưỡng
# nóng, mean là nền cả ngày, sum cho đại lượng tích lũy (mưa, bức xạ).
# Không dùng lag, không lọc khung giờ. EDA mục 12 chọn tập con vào model.
CANDIDATE_AGG_RULES = {
    "t_max": ("temperature_2m", "max"),
    "t_min": ("temperature_2m", "min"),
    "t_mean": ("temperature_2m", "mean"),
    "at_max": ("apparent_temperature", "max"),
    "at_mean": ("apparent_temperature", "mean"),
    "rh_mean": ("relative_humidity_2m", "mean"),
    "rh_min": ("relative_humidity_2m", "min"),
    "rad_sum": ("shortwave_radiation", "sum"),
    "rad_max": ("shortwave_radiation", "max"),
    "rain_sum": ("rain", "sum"),
    "rain_max": ("rain", "max"),
    "rain_hours": ("rain", count_positive),
    "cloud_mean": ("cloud_cover", "mean"),
    "wind_mean": ("wind_speed_10m", "mean"),
    "wind_max": ("wind_speed_10m", "max"),
}


def invalid_mask(values, low, high):
    """True ở ô ngoài [low, high]; None = không chặn đầu đó.

    Dùng chung cho clean_raw và kiểm tra sơ bộ ở main để hai nơi đếm giống
    nhau.
    """
    bad = pd.Series(False, index=values.index)
    if low is not None:
        bad |= values < low
    if high is not None:
        bad |= values > high
    return bad


def clean_raw(load_raw, weather_raw, calendar_raw):
    """Làm sạch chỉ dựa trên cấu trúc (cơ sở: main mục 2).

    Quy ước ngày: với phụ tải, `date` là ngày gọi API và giữ nguyên, ngày
    đó gồm các mốc từ 00:30 đến 00:00 ngày kế. Với thời tiết, `date` là
    ngày lịch của `timestamp` (00:00 đến 23:00).

    Vào: load_raw [date, timestamp, north, central, south, system],
         weather_raw [region, point, timestamp, *config.WEATHER_VARS],
         calendar_raw [date, ...]
    Ra:  {"load_clean", "weather_clean", "calendar_clean"}. Cột `system`
         bị bỏ, không dùng.
    """
    load = load_raw.drop(columns="system").assign(
        date=pd.to_datetime(load_raw["date"]),
        timestamp=pd.to_datetime(load_raw["timestamp"]),
    )
    # Dữ liệu API ngoài: mốc phải nằm trong 00:30..00:00 của ngày gọi
    offset = load["timestamp"] - load["date"]
    outside = ~offset.between(pd.Timedelta("30min"), pd.Timedelta("24h"))
    assert not outside.any(), f"{outside.sum()} mốc ngoài ngày gọi API"

    weather = weather_raw.assign(timestamp=pd.to_datetime(weather_raw["timestamp"]))
    weather["date"] = weather["timestamp"].dt.normalize()
    calendar = calendar_raw.assign(date=pd.to_datetime(calendar_raw["date"]))

    keys = {"load": ["date", "timestamp"], "weather": ["point", "timestamp"]}
    for name, df in {"load": load, "weather": weather}.items():
        # Trùng khóa thì dừng để xem tay, không tự chọn dòng
        assert not df.duplicated(keys[name]).any(), f"{name}: trùng khóa"
        for col, (low, high) in INVALID_RULES[name].items():
            df[col] = df[col].mask(invalid_mask(df[col], low, high))
    return {"load_clean": load, "weather_clean": weather, "calendar_clean": calendar}


def build_daily(tables):
    """Gộp 3 bảng *_clean thành 1 dòng / (ngày, vùng) = daily_candidates.

    Phụ tải: nội suy theo thời gian các mốc NaN rời rạc (chỉ dùng mốc kề,
    không học tham số), rồi lấy max trong ngày làm peak_mw. Thời tiết:
    trung bình 5 điểm của vùng theo từng giờ, sau đó thống kê ngày theo
    CANDIDATE_AGG_RULES (không gian trước, thời gian sau, tránh một điểm
    nóng cục bộ kéo lệch max của cả vùng; 5 điểm lấy trung bình đều vì chưa
    có trọng số theo tỉnh). Lịch ghép theo `date`, chung cho 3 vùng.

    Vào: {"load_clean", "weather_clean", "calendar_clean"} (không bị sửa)
    Ra:  DataFrame [date, region, peak_mw, *CANDIDATE_AGG_RULES, *lịch]
    """
    load = tables["load_clean"].sort_values("timestamp").set_index("timestamp")
    load[config.REGIONS] = load[config.REGIONS].interpolate(
        method="time", limit=config.INTERP_LIMIT
    )
    assert load[config.REGIONS].notna().all().all(), "phụ tải còn NaN"
    peak = (
        load.groupby("date")[config.REGIONS]
        .max()
        .reset_index()
        .melt(id_vars="date", var_name="region", value_name=config.TARGET)
    )

    hourly = (
        tables["weather_clean"]
        .groupby(["date", "region", "timestamp"], as_index=False)[config.WEATHER_VARS]
        .mean()
    )
    weather_daily = hourly.groupby(config.KEY_COLS, as_index=False).agg(
        **CANDIDATE_AGG_RULES
    )

    daily = (
        peak.merge(weather_daily, on=config.KEY_COLS, validate="one_to_one")
        .merge(tables["calendar_clean"], on="date", validate="many_to_one")
        .sort_values(config.KEY_COLS, ignore_index=True)
    )
    expected = len(tables["calendar_clean"]) * len(config.REGIONS)
    assert len(daily) == expected, f"{len(daily)} dòng, kỳ vọng {expected}"
    assert daily.notna().all().all(), "bảng ngày còn NaN"
    return daily


def split_train_test(tables):
    """Chia theo năm, không xáo trộn: train < TEST_YEAR, test = TEST_YEAR.

    Vào: dict tên bảng -> DataFrame, mỗi bảng có cột `date`
    Ra:  {"train": dict, "test": dict}, cùng tên bảng
    """
    out = {split: {} for split in config.SPLITS}
    for name, table in tables.items():
        is_test = table["date"].dt.year >= config.TEST_YEAR
        out["train"][name] = table[~is_test]
        out["test"][name] = table[is_test]
    return out


def clean_and_split():
    """Bước 1: đọc raw, làm sạch, gộp ngày x vùng, chia tập, ghi interim.

    Ra: {"<tập>: <bảng>": số dòng}
    """
    tables = clean_raw(
        pd.read_csv(config.LOAD_RAW, encoding="utf-8-sig"),
        pd.read_csv(config.WEATHER_RAW),
        pd.read_csv(config.CALENDAR_RAW, encoding="utf-8-sig"),
    )
    tables["daily_candidates"] = build_daily(tables)
    report = {}
    for split, part in split_train_test(tables).items():
        folder = config.INTERIM_DIR / split
        folder.mkdir(parents=True, exist_ok=True)
        for name, table in part.items():
            table.to_csv(folder / f"{name}.csv", index=False)
            report[f"{split}: {name}"] = len(table)
    return report


def load_interim(split):
    """Đọc các bảng interim của một tập; cột thời gian về datetime64."""
    tables = {}
    for path in sorted((config.INTERIM_DIR / split).glob("*.csv")):
        df = pd.read_csv(path)
        for col in ("date", "timestamp"):
            if col in df:
                df[col] = pd.to_datetime(df[col])
        tables[path.stem] = df
    return tables


def make_features(df):
    """Tạo đặc trưng; dùng chung cho huấn luyện và predict_manual (1 dòng).

    Vào: df có date, region, t_max, t_min, các cột lịch
    Ra:  df + cột đặc trưng mới, cùng số dòng
    Ràng buộc để hai đường gọi cho cùng kết quả:
      - kết quả mỗi dòng chỉ phụ thuộc dòng đó: không mean/quantile/shift
        trên nhiều dòng (biến đổi học tham số thuộc Pipeline);
      - không đọc peak_mw (lúc demo không có).
    """
    df = df.copy()
    # Xu hướng tuyến tính theo năm
    # Mùa vụ liên tục (ngày 365 kề ngày 1) bằng chuỗi Fourier 2 cặp
    # sin/cos thay cho tháng rời rạc: bậc 1 bắt một đỉnh/năm, bậc 2 bắt đỉnh
    # kép (miền Bắc: tháng 6-8 và 11-12)
    df["year_idx"] = df["date"].dt.year - pd.Timestamp(config.START_DATE).year
    angle = 2 * np.pi * df["date"].dt.dayofyear / 365.25
    df["doy_sin"], df["doy_cos"] = np.sin(angle), np.cos(angle)
    df["doy_sin2"], df["doy_cos2"] = np.sin(2 * angle), np.cos(2 * angle)
    # Biên độ nhiệt thay cho t_min (t_max, t_min, t_range cộng tuyến: chỉ
    # giữ hai trong ba, EDA mục 12c)
    df["t_range"] = df["t_max"] - df["t_min"]
    # Tác động cận lễ chỉ rõ trong 1 ngày liền kề (EDA mục 5) nên dùng cờ;
    # cận Tết đơn điệu nên giữ dạng số days_*_tet có sẵn
    df["is_near_holiday"] = (
        (df["days_before_holiday"] == 1) | (df["days_after_holiday"] == 1)
    ).astype(int)
    return df


def run():
    """Bước 2: tạo đặc trưng trên interim/{train,test}/daily_candidates.

    Ghi processed/{split}/daily_region.csv. Cần chạy clean_and_split()
    trước. Ra: {tập: {"rows", "columns"}}
    """
    shapes = {}
    for split in config.SPLITS:
        daily = pd.read_csv(
            config.INTERIM_DIR / split / "daily_candidates.csv", parse_dates=["date"]
        )
        daily_region = make_features(daily)
        folder = config.PROCESSED_DIR / split
        folder.mkdir(parents=True, exist_ok=True)
        daily_region.to_csv(folder / "daily_region.csv", index=False)
        shapes[split] = {"rows": len(daily_region), "columns": daily_region.shape[1]}
    return shapes


def make_abt():
    """Bước 3: ABT = khóa (date, region) + target + biến chọn trong config.

    Đọc processed/{split}/daily_region.csv, ghi processed/{split}/abt.csv
    cho cả hai tập. Ra: {tập: {"rows", "columns"}}
    """
    columns = config.KEY_COLS + [config.TARGET] + config.ALL_FEATURES
    shapes = {}
    for split in config.SPLITS:
        folder = config.PROCESSED_DIR / split
        abt = pd.read_csv(folder / "daily_region.csv")[columns]
        abt.to_csv(folder / "abt.csv", index=False)
        shapes[split] = {"rows": len(abt), "columns": abt.shape[1]}
    return shapes
