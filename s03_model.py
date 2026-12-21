"""Mô hình: mỗi vùng một hồi quy tuyến tính mở rộng đa thức cho t_max
(cùng cấu trúc Pipeline, bậc riêng), biến mục tiêu lấy log. Kèm mô hình cây
để đối chiếu.

`features` là dict nhóm -> danh sách cột (cấu trúc của config.FEATURES).
Mọi chỉ số tính riêng từng vùng: gộp ba vùng làm R^2 cao giả tạo do chênh
quy mô giữa các vùng.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    r2_score,
    root_mean_squared_error,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    OneHotEncoder,
    PolynomialFeatures,
    StandardScaler,
)

import config
import s01_raw_data as s01
import s02_preprocess as s02


def x_cols(features):
    """Danh sách cột đầu vào của mọi nhóm trong `features`."""
    return [c for cols in features.values() for c in cols]


def without(features, cols):
    """Bản sao `features` đã bỏ các cột trong `cols` (cho ablation)."""
    return {g: [c for c in cs if c not in cols] for g, cs in features.items()}


def make_pipeline(degree, features=config.FEATURES, log=True):
    """Pipeline hồi quy tuyến tính; scale và One-Hot nằm trong Pipeline để
    chỉ fit trên train, tránh rò rỉ.

    StandardScaler chỉ cho biến liên tục/thứ bậc; cờ 0/1 giữ nguyên để hệ
    số đọc được thành %; weekday One-Hot bỏ một cột (mốc = thứ Hai). Nhóm
    rỗng (ablation) bị ColumnTransformer bỏ qua.
    Target lấy log vì tác động tăng trưởng, ngày nghỉ tính theo % (EDA mục
    3, 5); exp(hệ số) - 1 = % thay đổi. TransformedTargetRegressor đưa dự
    đoán về MW. np.log/np.exp (không lambda) để joblib.dump được.

    Vào: degree (int), bậc đa thức cho features["poly"]; log (bool)
    Ra:  TransformedTargetRegressor bọc Pipeline chưa fit
    """
    poly = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("poly", PolynomialFeatures(degree=degree, include_bias=False)),
        ]
    )
    prep = ColumnTransformer(
        [
            ("poly", poly, features["poly"]),
            ("num", StandardScaler(), features["num"]),
            ("bin", "passthrough", features["bin"]),
            ("cat", OneHotEncoder(drop="first", sparse_output=False), features["cat"]),
        ]
    )
    return TransformedTargetRegressor(
        regressor=Pipeline([("prep", prep), ("reg", LinearRegression())]),
        func=np.log if log else None,
        inverse_func=np.exp if log else None,
    )


def make_tree_pipeline(estimator, features=config.FEATURES):
    """Pipeline mô hình cây trên cùng tập biến. Không scale, không log
    (cây bất biến với phép biến đổi đơn điệu của biến vào); weekday One-Hot.
    """
    prep = ColumnTransformer(
        [
            (
                "num",
                "passthrough",
                features["num"] + features["poly"] + features["bin"],
            ),
            ("cat", OneHotEncoder(sparse_output=False), features["cat"]),
        ]
    )
    return Pipeline([("prep", prep), ("reg", estimator)])


def select_degree(region_df, degrees, log=True):
    """k-fold theo năm trên MỘT vùng: mỗi năm lần lượt làm validation.

    Vào: region_df = abt train của một vùng (cột date kiểu datetime);
         degrees = iterable[int]
    Ra:  DataFrame index = degree, cột train, val (RMSE MW, trung bình các
         fold)
    """
    years = region_df["date"].dt.year
    cols, target = x_cols(config.FEATURES), config.TARGET
    rows = []
    for degree in degrees:
        for year in sorted(years.unique()):
            fit_df, val_df = region_df[years != year], region_df[years == year]
            model = make_pipeline(degree, log=log).fit(fit_df[cols], fit_df[target])
            rmse = {
                name: root_mean_squared_error(d[target], model.predict(d[cols]))
                for name, d in (("train", fit_df), ("val", val_df))
            }
            rows.append({"degree": degree, **rmse})
    folds = pd.DataFrame(rows).groupby("degree")
    return pd.DataFrame(
        {
            "train": folds["train"].mean(),
            "val": folds["val"].mean(),
        }
    )


def fit_models(train, unfitted, features=config.FEATURES):
    """Fit mô hình của mỗi vùng trên đúng dữ liệu vùng đó.

    Vào: train = abt train; unfitted = {vùng: mô hình chưa fit}
    Ra:  {vùng: mô hình đã fit}
    """
    cols = x_cols(features)
    groups = dict(tuple(train.groupby("region")))
    return {
        reg: model.fit(groups[reg][cols], groups[reg][config.TARGET])
        for reg, model in unfitted.items()
    }


def predict(models, df, features=config.FEATURES):
    """Dự đoán (MW) cho từng dòng bằng mô hình của đúng vùng dòng đó.

    Ra: Series cùng index với df
    """
    cols = x_cols(features)
    parts = [
        pd.Series(models[reg].predict(g[cols]), index=g.index)
        for reg, g in df.groupby("region")
    ]
    return pd.concat(parts).reindex(df.index)


def evaluate_by_region(df, y_hat):
    """MAE/RMSE (MW), MAPE (%), R^2 (so với dự đoán bằng trung bình).

    Vào: df có region, peak_mw; y_hat Series cùng index với df
    Ra:  DataFrame index = vùng, cột MAE/RMSE/MAPE/R2
    """
    rows = {}
    for reg, g in df.groupby("region"):
        y, p = g[config.TARGET], y_hat[g.index]
        rows[reg] = {
            "MAE": mean_absolute_error(y, p),
            "RMSE": root_mean_squared_error(y, p),
            "MAPE": mean_absolute_percentage_error(y, p) * 100,
            "R2": r2_score(y, p),
        }
    return pd.DataFrame(rows).T


def save_model(models):
    """joblib lưu nguyên dict Pipeline đã fit, gồm cả scaler và encoder."""
    config.MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(models, config.MODEL_DIR / "model.joblib")


def load_model():
    """Nạp dict {vùng: Pipeline đã fit} để predict mà không cần train lại."""
    return joblib.load(config.MODEL_DIR / "model.joblib")


def predict_manual(models, date, region, **weather):
    """Dựng 1 dòng đầu vào bằng đúng các hàm tạo biến lúc huấn luyện, rồi
    predict bằng mô hình của vùng đó.

    Vào: date "YYYY-MM-DD"; region thuộc config.REGIONS; weather = đúng
         các key của config.WEATHER_INPUTS
    Ra:  float, đỉnh phụ tải dự đoán (MW)
    """
    wrong = set(weather) ^ set(config.WEATHER_INPUTS)
    if wrong:
        raise KeyError(f"Tham số thời tiết thiếu hoặc thừa: {sorted(wrong)}")
    row = s01.make_calendar_features(date, date)
    row = s02.make_features(row.assign(region=region, **weather))
    return float(models[region].predict(row[x_cols(config.FEATURES)])[0])
