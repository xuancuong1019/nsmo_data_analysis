"""Tiền xử lý: raw -> interim -> processed (B0-B3).

Luồng: kiểm tra sơ bộ raw (main, chỉ đếm) -> B0 làm sạch không học tham
số, nội suy mốc phụ tải lỗi, gộp về ngày x vùng, chia train/test theo năm
-> EDA A (chỉ interim/train) -> B1 kiểm tra bảng ngày, bỏ biến thời tiết
đã loại ở A -> B2 tạo đặc trưng -> EDA B chọn biến -> B3 ABT.
"""

import numpy as np
import pandas as pd

import config

# giá trị không hợp lệ -> NaN, theo miền vật lý thông dụng. Dạng
# {"<bảng>": {"<cột>": (min, max)}}, đóng hai đầu, None = không chặn. Phụ
# tải phải > 0 nên chặn dưới 0.1 MW.
INVALID_RULES = {
    "load": {col: (0.1, None) for col in config.REGIONS},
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
    return int((values > 0).sum())


# thống kê ngày ứng viên theo cơ sở vật lý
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
# D1.1 (EDA A7): 5 biến trùng thông tin (|rho| > 0,87) với biến đại diện
# mạnh hơn bị bỏ ở B1.
DROPPED_WEATHER = ["at_mean", "rad_max", "rain_max", "wind_max", "rh_mean"]
# Khóa của DAILY_AGG_RULES cũng là bộ tham số thời tiết của predict_manual.
DAILY_AGG_RULES = {
    k: v for k, v in CANDIDATE_AGG_RULES.items() if k not in DROPPED_WEATHER
}


# ---------- B0: làm sạch + nội suy + gộp ngày x vùng + chia tập ----------
def invalid_mask(values, low, high):
    bad = pd.Series(False, index=values.index)
    if low is not None:
        bad |= values < low
    if high is not None:
        bad |= values > high
    return bad


def clean_raw(load_raw, weather_raw, calendar_raw):
    """Làm sạch chỉ dựa trên cấu trúc (cơ sở: kiểm tra sơ bộ ở main).
    Quy ước ngày (D0.3, D0.4): với phụ tải, `date` là ngày gọi API và giữ
    nguyên, ngày đó gồm các mốc từ 00:30 đến 00:00 ngày kế. Với thời tiết,
    `date` là ngày lịch của `timestamp` (00:00 đến 23:00).
    """
    load = load_raw.drop(columns="system").assign(
        date=pd.to_datetime(load_raw["date"]),
        timestamp=pd.to_datetime(load_raw["timestamp"]),
    )
    weather = weather_raw.assign(timestamp=pd.to_datetime(weather_raw["timestamp"]))
    weather["date"] = weather["timestamp"].dt.normalize()
    calendar = calendar_raw.assign(date=pd.to_datetime(calendar_raw["date"]))

    keys = {"load": ["date", "timestamp"], "weather": ["point", "timestamp"]}
    for name, df in {"load": load, "weather": weather}.items():
        # D0.2: trùng khóa thì dừng để xem tay, không tự chọn dòng
        assert not df.duplicated(keys[name]).any(), f"{name}: trùng khóa"
        for col, (low, high) in INVALID_RULES[name].items():
            df[col] = df[col].mask(invalid_mask(df[col], low, high))
    return {"load_clean": load, "weather_clean": weather, "calendar_clean": calendar}


def build_daily(tables):
    """Gộp 3 bảng *_clean thành 1 dòng / (ngày, vùng) = daily_candidates.
    Phụ tải: nội suy theo thời gian các mốc NaN rời rạc (D0.5), rồi lấy max
    trong ngày làm peak_mw. Thời tiết: trung bình 5 điểm của vùng theo từng
    giờ (D0.7), sau đó thống kê ngày theo CANDIDATE_AGG_RULES (D0.8: không
    gian trước, thời gian sau, tránh một điểm nóng cục bộ kéo lệch max của
    cả vùng). Lịch ghép theo `date`, cùng một dòng lịch cho 3 vùng.
    """
    load = tables["load_clean"].sort_values("timestamp").set_index("timestamp")
    # limit=4: chỉ lấp đoạn khuyết tối đa 2 giờ; dài hơn là lỗi khác
    load[config.REGIONS] = load[config.REGIONS].interpolate(method="time", limit=4)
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

    return (
        peak.merge(weather_daily, on=config.KEY_COLS, validate="one_to_one")
        .merge(tables["calendar_clean"], on="date", validate="many_to_one")
        .sort_values(config.KEY_COLS, ignore_index=True)
    )


def split_train_test(tables):
    # Chia theo năm, không xáo trộn: train < TEST_YEAR, test = TEST_YEAR.
    out = {split: {} for split in config.SPLITS}
    for name, table in tables.items():
        is_test = table["date"].dt.year >= config.TEST_YEAR
        out["train"][name] = table[~is_test]
        out["test"][name] = table[is_test]
    return out


def clean_and_split():
    # B0: đọc raw, làm sạch, gộp ngày x vùng, chia tập, ghi interim.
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
    # Đọc các bảng interim của một tập; cột thời gian về datetime64.
    tables = {}
    for path in sorted((config.INTERIM_DIR / split).glob("*.csv")):
        df = pd.read_csv(path)
        for col in ("date", "timestamp"):
            if col in df:
                df[col] = pd.to_datetime(df[col])
        tables[path.stem] = df
    return tables


# ---------- B1: kiểm tra bảng ngày, bỏ biến đã loại ----------
def validate_daily(df):
    # Kiểm tra daily_candidates còn NaN không rồi bỏ DROPPED_WEATHER (D1.1).
    # Chỉ kiểm tra, không sửa số liệu: ngoại lệ ngày chủ yếu là ngày nghỉ
    # thật (D1.2), nên không gắn cờ, không loại.
    assert df.notna().all().all(), "bảng ngày còn NaN"
    return df.drop(columns=DROPPED_WEATHER)


# ---------- B2: tạo đặc trưng ----------
def make_features(df):
    """Tạo đặc trưng; dùng chung cho huấn luyện và predict_manual (1 dòng).

    Vào: df có date, region, các cột của DAILY_AGG_RULES, các cột lịch
    Ra:  df + cột đặc trưng mới, cùng số dòng
    Ràng buộc để hai đường gọi cho cùng kết quả:
      - kết quả mỗi dòng chỉ phụ thuộc dòng đó: không mean/quantile/shift
        trên nhiều dòng (biến đổi học tham số thuộc Pipeline);
      - không đọc peak_mw (lúc demo không có);
      - biến theo vùng tạo bằng vòng lặp config.REGIONS, không dùng
        pd.get_dummies (df 1 dòng chỉ sinh ra cột của 1 vùng).
    """
    df = df.copy()
    # D2.2: xu hướng tuyến tính theo năm; mùa vụ liên tục (ngày 365 kề ngày
    # 1) bằng 1 cặp sin/cos thay cho tháng rời rạc
    df["year_idx"] = df["date"].dt.year - pd.Timestamp(config.START_DATE).year
    angle = 2 * np.pi * df["date"].dt.dayofyear / 365.25
    df["doy_sin"], df["doy_cos"] = np.sin(angle), np.cos(angle)
    # Biên độ nhiệt (t_max, t_min, t_range cộng tuyến: D3.1 chỉ giữ hai)
    df["t_range"] = df["t_max"] - df["t_min"]
    # D2.1: rain_sum lệch phải mạnh (nhiều ngày 0), log1p giảm lệch và
    # vẫn xác định tại 0
    df["rain_log"] = np.log1p(df["rain_sum"])
    # D2.4: tác động cận lễ chỉ rõ trong 1 ngày liền kề nên dùng cờ thay
    # vì số ngày (cận Tết đơn điệu, giữ dạng số có sẵn days_*_tet)
    df["is_near_holiday"] = (
        (df["days_before_holiday"] == 1) | (df["days_after_holiday"] == 1)
    ).astype(int)
    # D2.3: độ dốc nhiệt độ khác nhau giữa các vùng
    for region in config.REGIONS:
        df[f"t_max_{region}"] = df["t_max"] * (df["region"] == region)
    return df


def run():
    """B1-B2 trên interim/{train,test}/daily_candidates.csv.

    Ghi processed/{split}/daily_region.csv. Cần chạy clean_and_split()
    trước. Ra: {tập: {"rows", "columns"}}
    """
    shapes = {}
    for split in config.SPLITS:
        daily = pd.read_csv(
            config.INTERIM_DIR / split / "daily_candidates.csv", parse_dates=["date"]
        )
        daily_region = make_features(validate_daily(daily))
        folder = config.PROCESSED_DIR / split
        folder.mkdir(parents=True, exist_ok=True)
        daily_region.to_csv(folder / "daily_region.csv", index=False)
        shapes[split] = {"rows": len(daily_region), "columns": daily_region.shape[1]}
    return shapes


# ---------- B3: ABT ----------
def make_abt():
    """ABT = khóa (date, region) + target + biến đã chọn trong config.

    Đọc processed/{split}/daily_region.csv, ghi processed/{split}/abt.csv
    cho cả hai tập. Ra: {tập: {"rows", "columns"}}
    """
    # region vừa là khóa vừa là biến phân loại, giữ một lần
    columns = list(
        dict.fromkeys(config.KEY_COLS + [config.TARGET] + config.ALL_FEATURES)
    )
    shapes = {}
    for split in config.SPLITS:
        folder = config.PROCESSED_DIR / split
        abt = pd.read_csv(folder / "daily_region.csv")[columns]
        abt.to_csv(folder / "abt.csv", index=False)
        shapes[split] = {"rows": len(abt), "columns": abt.shape[1]}
    return shapes
