"""Tiền xử lý: raw -> interim -> processed (B1-B5).

Phần đã cố định: danh sách bước, bảng vào/ra, run(), make_abt().
Phần chưa chốt: nội dung B1-B4. Các dòng "Ví dụ" chỉ minh họa, nhóm thay theo quyết định D...

Kiểu trả về:
    process_load, merge_tables, validate_daily -> (DataFrame, report)
    process_weather                            -> (dict tên bảng -> DataFrame, report)
    make_features                              -> DataFrame
    make_abt                                   -> report
report = {việc đã làm: số đếm tính từ dữ liệu}.
Quy ước chung: cột `date` là datetime64 không timezone, phần giờ = 00:00.
"""
import pandas as pd

import config

# TODO D2.4: các cột thời tiết mức ngày. Các key ở đây cũng là bộ tham số thời tiết
# mà s03.predict_manual bắt buộc nhận, nên chỉ chứa cột lấy trực tiếp từ phép gộp.
# Cột tính từ các cột này (vd hiệu max - min) đặt trong make_features.
# Ví dụ dạng: {"<tên cột ngày>": ("<biến theo giờ>", "<hàm gộp>")}
DAILY_AGG_RULES = {}


# ---------- B1: phụ tải 30 phút -> ngày x vùng ----------
def process_load(load_raw):
    """Làm sạch ở mức 30 phút rồi gộp về ngày, vì sau khi gộp thì lỗi từng mốc bị che mất.

    Vào: load_raw [date, timestamp, north, central, south, system]
    Ra:  load_daily, 1 dòng / (date, region), tối thiểu [date, region, peak_mw, peak_hour, mean_mw]
    """
    report = {"rows_in": len(load_raw)}
    # TODO chuyển sang dạng dài (sau khi đối chiếu system với tổng 3 vùng):
    #      load_raw.melt(id_vars=["date", "timestamp"], value_vars=config.REGIONS,
    #                    var_name="region", value_name="load_mw")
    # TODO xác nhận `date` (đang là ngày truy vấn API): kiểm tra ở EDA A2 xem nó đã gồm 00:30..00:00(+1) chưa;
    #      nếu chưa thì suy date từ timestamp (mốc 00:00 thuộc ngày trước)
    # TODO D1.1, D1.2: mốc thiếu, giá trị bất thường, đối chiếu HT... -> ghi số đếm vào report
    #      Ví dụ: report["duplicated_rows"] = int(load_raw.duplicated().sum())
    # TODO D1.3: gộp theo config.KEY_COLS. Chốt và ghi vào docstring kiểu của peak_hour
    #      (vd float 14.5, int 14 hoặc chuỗi "14:30") để EDA B4 dùng cùng kiểu
    raise NotImplementedError("B1 process_load")


# ---------- B2: thời tiết điểm x giờ -> vùng x giờ -> vùng x ngày ----------
def process_weather(weather_raw):
    """Đưa thời tiết từ (điểm, giờ) về (ngày, vùng) để cùng mức với phụ tải.

    Vào: weather_raw [region, point, timestamp, *config.WEATHER_VARS]
    Ra:  (tables, report), với tables = {
           "weather_region_hourly": 1 dòng / (region, timestamp),
           "weather_region_daily":  1 dòng / (date, region), cột = date, region, *DAILY_AGG_RULES
         }
    """
    report = {"rows_in": len(weather_raw)}
    # TODO chuyển timestamp sang datetime
    # TODO D2.1: khuyết, giá trị ngoài miền vật lý -> report
    # TODO D2.2: cách gộp các điểm thành vùng. Ví dụ: groupby(["region", "timestamp"]).mean()
    # TODO D2.3, D2.4: thứ tự gộp và thống kê ngày. Ví dụ: groupby(...).agg(**DAILY_AGG_RULES)
    raise NotImplementedError("B2 process_weather")


# ---------- B3: ghép ----------
def merge_tables(load_daily, weather_daily, calendar_raw):
    """Ghép theo khóa: phụ tải - thời tiết là một-một, bảng ngày - lịch là nhiều-một.

    Vào: load_daily, weather_daily (khóa: date, region); calendar_raw (khóa: date)
    Ra:  merged, 1 dòng / (date, region)
    """
    report = {"rows_in": len(load_daily)}
    # TODO ghép (cột date của cả ba bảng phải cùng kiểu datetime64), kiểm tra số dòng, khóa, số dòng không khớp -> report
    #      Ví dụ: load_daily.merge(weather_daily, on=config.KEY_COLS, validate="one_to_one")
    raise NotImplementedError("B3 merge_tables")


# ---------- B4: kiểm tra mức ngày + tạo đặc trưng ----------
def validate_daily(df):
    """Kiểm tra bảng ngày trước khi tạo đặc trưng.

    Vào: merged
    Ra:  (df cùng số dòng, có thể thêm cột cờ; report)
    Lưu ý: cờ tính từ target hoặc từ thống kê nhiều dòng không dùng làm đặc trưng
    (không tính lại được khi demo 1 dòng).
    """
    report = {"rows_in": len(df)}
    # TODO D4.1: NaN còn lại, khóa trùng
    # TODO D4.2: cách phát hiện và xử lý ngoại lệ mức ngày. Ví dụ: cờ theo IQR trong từng region
    raise NotImplementedError("B4 validate_daily")


def make_features(df):
    """Tạo đặc trưng; dùng chung cho huấn luyện (nhiều dòng) và predict_manual (1 dòng).

    Vào: df có date, region, các cột của DAILY_AGG_RULES, các cột lịch đã đổi tên
    Ra:  df + cột đặc trưng mới, cùng số dòng
    Ràng buộc để hai đường gọi cho cùng kết quả:
      - kết quả mỗi dòng chỉ phụ thuộc dòng đó: không mean/quantile/shift trên nhiều dòng;
      - không đọc peak_mw, peak_hour, mean_mw (lúc demo không có);
      - biến theo vùng tạo bằng vòng lặp config.REGIONS, không dùng pd.get_dummies
        (df 1 dòng chỉ sinh ra cột của 1 vùng).
    """
    df = df.copy()
    # TODO D4.3, D4.4, D4.5: thêm các đặc trưng đã chốt. Ví dụ:
    #   df["year_idx"] = df["date"].dt.year - pd.Timestamp(config.START_DATE).year
    #   for r in config.REGIONS:
    #       df[f"t_max_{r}"] = df["t_max"] * (df["region"] == r)
    raise NotImplementedError("B4 make_features")


# ---------- B5: ABT ----------
def make_abt():
    """ABT = khóa (date, region) + target + biến đã chọn trong config.

    Đọc: processed/daily_region.csv. Ghi: processed/abt.csv. Trả về: report.
    """
    features = config.FEATURES_NUM + config.FEATURES_POLY + config.FEATURES_CAT
    assert features, "Chưa điền FEATURES_* trong config.py (D5.1)"
    duplicated = sorted({c for c in features if features.count(c) > 1})
    assert not duplicated, f"Biến bị khai báo nhiều lần trong FEATURES_*: {duplicated}"
    forbidden = sorted({"date", config.TARGET, "peak_hour", "mean_mw"} & set(features))
    assert not forbidden, f"Không được dùng làm đặc trưng: {forbidden}"

    df = pd.read_csv(config.PROCESSED_DIR / "daily_region.csv")
    # region có thể vừa là khóa vừa nằm trong FEATURES_CAT -> bỏ lặp, giữ thứ tự
    abt = df[list(dict.fromkeys(config.KEY_COLS + [config.TARGET] + features))]
    abt.to_csv(config.PROCESSED_DIR / "abt.csv", index=False)
    return {"rows_in": len(df), "columns_in": df.shape[1], "rows_out": len(abt), "features": len(features)}


# ---------- điều phối B1-B4 ----------
def run():
    """Chạy B1-B4, ghi interim và daily_region; trả {bước: report} để main hiển thị."""
    config.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    reports = {}

    load_daily, reports["B1 load"] = process_load(pd.read_csv(config.LOAD_RAW, encoding="utf-8-sig"))
    load_daily.to_csv(config.INTERIM_DIR / "load_daily.csv", index=False)

    weather, reports["B2 weather"] = process_weather(pd.read_csv(config.WEATHER_RAW))
    for name, table in weather.items():
        table.to_csv(config.INTERIM_DIR / f"{name}.csv", index=False)

    calendar_raw = pd.read_csv(config.CALENDAR_RAW, encoding="utf-8-sig", parse_dates=["date"])
    merged, reports["B3 merge"] = merge_tables(load_daily, weather["weather_region_daily"], calendar_raw)
    merged.to_csv(config.INTERIM_DIR / "merged.csv", index=False)

    checked, reports["B4 validate"] = validate_daily(merged)
    daily_region = make_features(checked)
    reports["B4 features"] = {"columns_in": checked.shape[1], "columns_out": daily_region.shape[1]}
    daily_region.to_csv(config.PROCESSED_DIR / "daily_region.csv", index=False)
    return reports
