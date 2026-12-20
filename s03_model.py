"""Mô hình: hồi quy tuyến tính mở rộng đa thức trong sklearn Pipeline."""
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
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


def make_pipeline(degree):
    """Scale, One-Hot nằm trong Pipeline để chỉ fit trên train, tránh rò rỉ.

    Vào: degree (int), bậc đa thức cho config.FEATURES_POLY
    Ra:  Pipeline chưa fit
    """
    transformers = []
    if config.FEATURES_POLY:
        poly_pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("poly", PolynomialFeatures(degree=degree, include_bias=False)),
        ])
        transformers.append(("poly", poly_pipe, config.FEATURES_POLY))
    if config.FEATURES_NUM:
        transformers.append(("num", StandardScaler(), config.FEATURES_NUM))
    if config.FEATURES_CAT:
        encoder = OneHotEncoder(drop="first", handle_unknown="ignore",
                                sparse_output=False)
        transformers.append(("cat", encoder, config.FEATURES_CAT))
    return Pipeline([
        ("prep", ColumnTransformer(transformers=transformers)),
        ("reg", LinearRegression()),
    ])


def evaluate(y, y_hat):
    """MAE/RMSE theo MW, MAPE theo %, R^2 so với dự đoán bằng trung bình.

    Vào: y, y_hat cùng độ dài. Ra: dict {"MAE", "RMSE", "MAPE", "R2"}
    """
    return {
        "MAE": float(mean_absolute_error(y, y_hat)),
        "RMSE": float(root_mean_squared_error(y, y_hat)),
        "MAPE": float(mean_absolute_percentage_error(y, y_hat) * 100),
        "R2": float(r2_score(y, y_hat)),
    }


def select_degree(train, degrees):
    """k-fold theo năm: mỗi năm lần lượt làm validation, không xáo trộn.

    Vào: train = abt tập train (cột date kiểu datetime); degrees = list[int]
    Ra:  DataFrame index = degree, 2 cột ["train", "val"]: cùng một độ đo
         (RMSE, MW), trung bình các fold (main vẽ chung một trục y)
    """
    x_cols, target = config.ALL_FEATURES, config.TARGET
    years = train["date"].dt.year
    rows = []
    for degree in degrees:
        folds = []
        for year in sorted(years.unique()):
            fit_df, val_df = train[years != year], train[years == year]
            model = make_pipeline(degree).fit(fit_df[x_cols], fit_df[target])
            folds.append([
                root_mean_squared_error(d[target], model.predict(d[x_cols]))
                for d in (fit_df, val_df)])
        rows.append(pd.DataFrame(folds, columns=["train", "val"])
                    .mean().rename(degree))
    return pd.DataFrame(rows).rename_axis("degree")


def save_model(model):
    """joblib lưu nguyên Pipeline đã fit, gồm cả scaler và encoder."""
    config.MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, config.MODEL_DIR / "model.joblib")


def load_model():
    """Nạp Pipeline đã fit để predict mà không cần train lại."""
    return joblib.load(config.MODEL_DIR / "model.joblib")


def predict_manual(model, date, region, **weather):
    """Dựng 1 dòng đầu vào bằng đúng các hàm tạo biến lúc huấn luyện, rồi
    predict.

    Vào: date "YYYY-MM-DD"; region thuộc config.REGIONS;
         weather = đúng các key của s02.DAILY_AGG_RULES (thiếu key sẽ báo
         KeyError)
    Ra:  float, đỉnh phụ tải dự đoán (MW)
    """
    # Giữ lại: OneHotEncoder(handle_unknown="ignore") không báo lỗi khi gõ
    # sai vùng mà âm thầm coi là vùng làm mốc
    assert region in config.REGIONS, f"region phải thuộc {config.REGIONS}"
    row = s01.make_calendar_features(date, date)
    row = s02.make_features(row.assign(region=region, **weather))
    return float(model.predict(row[config.ALL_FEATURES])[0])
