"""Thu thập dữ liệu thô: phụ tải NSMO, thời tiết Open-Meteo, lịch nghỉ."""
import json
import time

import pandas as pd
import requests
from lunar_vn import LunarDate, lunar_to_solar  # Tết, Giỗ Tổ tính theo âm lịch

import config

FMT = "%Y-%m-%d"


def has_data(data, keys):
    """True nếu đi được theo chuỗi khóa `keys` và giá trị cuối không rỗng."""
    for key in keys:
        if not isinstance(data, dict) or not data.get(key):
            return False
        data = data[key]
    return True


def fetch_cached(url, params, file_cache, keys, headers=None, verify=True):
    """GET JSON có cache; chỉ cache khi payload có dữ liệu tại `keys`.

    API có thể trả 200 kèm lỗi nên kiểm tra nội dung, không chỉ mã HTTP.
    Cache không hợp lệ sẽ được tải lại.
    """
    if file_cache.exists():
        data = json.loads(file_cache.read_text(encoding="utf-8"))
        if has_data(data, keys):
            return data

    error = None
    for attempt in range(1, config.REQUEST_RETRIES + 1):
        try:
            r = requests.get(url, params=params, headers=headers,
                             timeout=60, verify=verify)
            if r.status_code == 200:
                data = r.json()
                if has_data(data, keys):
                    file_cache.parent.mkdir(parents=True, exist_ok=True)
                    file_cache.write_text(
                        json.dumps(data, ensure_ascii=False),
                        encoding="utf-8")
                    time.sleep(config.REQUEST_PAUSE)
                    return data
            error = f"HTTP {r.status_code}, không có dữ liệu: {r.text[:200]}"
            if r.status_code == 429:
                time.sleep(config.RATE_LIMIT_WAIT)
        except (requests.RequestException, ValueError) as e:
            error = str(e)  # lỗi mạng hoặc JSON hỏng
        time.sleep(2 * attempt)
    raise RuntimeError(error)


def fetch_load(start, end):
    """API NSMO trả 48 mốc 30 phút cho mỗi ngày truy vấn -> một bảng.

    Cột: date (ngày truy vấn), timestamp, north, central, south, system (MW).
    """
    verify = str(config.NSMO_CERT) if config.NSMO_CERT.exists() else True
    days = pd.date_range(start, end, freq="D")
    tables, failed = [], []
    for i, day in enumerate(days, 1):
        key = day.strftime(FMT)
        try:
            data = fetch_cached(
                config.NSMO_URL, {"day": day.strftime("%d/%m/%Y")},
                config.CACHE_DIR / "nsmo" / f"{key}.json",
                ("result", "data", "phuTais"), config.NSMO_HEADERS, verify)
        except RuntimeError as e:  # gồm cả ngày API trả phuTais rỗng
            failed.append(f"{key}: {e}")
            continue
        rows = data["result"]["data"]["phuTais"]
        table = {col: [row[field] for row in rows]
                 for col, field in config.NSMO_FIELDS.items()}
        tables.append(pd.DataFrame({"date": key, **table}))
        if i % 50 == 0 or i == len(days):
            print(f"NSMO: {i}/{len(days)} ngày")

    # Dừng nếu còn lỗi để không ghi bảng raw thiếu ngày; chạy lại chỉ tải
    # phần chưa có cache.
    if failed:
        msg = "\n".join(failed[:10])
        raise RuntimeError(f"{len(failed)} ngày lỗi:\n{msg}")
    return pd.concat(tables, ignore_index=True)


def fetch_weather(start, end, points):
    """Open-Meteo trả chuỗi giờ theo tọa độ -> gọi theo (điểm, năm).

    Cột: region, point, timestamp, *config.WEATHER_VARS.
    """
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    tables, failed = [], []
    for region, region_points in points.items():
        for point, lat, lon in region_points:
            for year in range(start.year, end.year + 1):
                first = max(start, pd.Timestamp(year, 1, 1)).strftime(FMT)
                last = min(end, pd.Timestamp(year, 12, 31)).strftime(FMT)
                params = {
                    "latitude": lat, "longitude": lon,
                    "start_date": first, "end_date": last,
                    "hourly": ",".join(config.WEATHER_VARS),
                    "models": config.OPENMETEO_MODEL,
                    "timezone": config.OPENMETEO_TZ,
                }
                file_cache = (config.CACHE_DIR / "weather"
                              / f"{point}_{first}_{last}.json")
                try:
                    data = fetch_cached(config.OPENMETEO_URL, params,
                                        file_cache, ("hourly", "time"))
                except RuntimeError as e:
                    failed.append(f"{point} {year}: {e}")
                    continue
                hourly = data["hourly"]
                tables.append(pd.DataFrame({
                    "region": region, "point": point,
                    "timestamp": hourly["time"],
                    **{v: hourly[v] for v in config.WEATHER_VARS},
                }))
            print(f"Open-Meteo: xong {region} / {point}")

    if failed:
        msg = "\n".join(failed[:10])
        raise RuntimeError(f"{len(failed)} phần lỗi:\n{msg}")
    return pd.concat(tables, ignore_index=True)


def compute_substitute_days(holidays, tet_days):
    """Điều 111 BLLĐ: lễ trùng Chủ nhật -> nghỉ bù ngày làm việc kế tiếp.

    Tết không sinh ngày bù (đã thống nhất, ghi nhận hạn chế).
    """
    substitutes = set()
    for day in holidays:
        if day.dayofweek == 6:
            nxt = day + pd.Timedelta(days=1)
            while (nxt in holidays or nxt in substitutes
                   or nxt in tet_days or nxt.dayofweek == 6):
                nxt += pd.Timedelta(days=1)
            substitutes.add(nxt)
    return pd.DatetimeIndex(sorted(substitutes))


def make_calendar_features(start, end):
    """10 cột lịch (Điều 111-112 BLLĐ); dùng được cho ngày bất kỳ."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)

    # Nới 1 năm mỗi phía để ngày đầu/cuối kỳ vẫn tìm được ngày nghỉ gần nhất
    fixed = [(1, 1), (4, 30), (5, 1), (9, 2)]
    holidays, tet_days = [], []
    for year in range(start.year - 1, end.year + 2):
        holidays += [pd.Timestamp(year, m, d) for m, d in fixed]
        holidays.append(pd.Timestamp(
            lunar_to_solar(LunarDate(10, 3, year))))  # Giỗ Tổ 10/3 âm
        new_year = pd.Timestamp(lunar_to_solar(LunarDate(1, 1, year)))
        # 30 Tết -> mùng 3
        tet_days += [new_year + pd.Timedelta(days=k) for k in (-1, 0, 1, 2)]

    holidays = pd.DatetimeIndex(sorted(set(holidays)))
    tet_days = pd.DatetimeIndex(sorted(set(tet_days)))
    substitutes = compute_substitute_days(holidays, tet_days)
    holidays = holidays.union(substitutes)

    dates = pd.date_range(start, end, freq="D")
    df = pd.DataFrame({
        "date": dates,
        "is_holiday": dates.isin(holidays).astype(int),  # gồm cả ngày bù
        "is_substitute_day": dates.isin(substitutes).astype(int),
        "is_tet": dates.isin(tet_days).astype(int),
    })
    for name, off_days, cap in [("holiday", holidays, config.HOLIDAY_CAP),
                                ("tet", tet_days, config.TET_CAP)]:
        before = [(off_days[off_days >= d].min() - d).days for d in dates]
        after = [(d - off_days[off_days <= d].max()).days for d in dates]
        df[f"days_before_{name}"] = pd.Series(before).clip(upper=cap)
        df[f"days_after_{name}"] = pd.Series(after).clip(upper=cap)
    df["weekday"] = dates.dayofweek  # 0 = thứ Hai ... 6 = Chủ nhật
    df["is_weekend"] = (dates.dayofweek >= 5).astype(int)
    return df
