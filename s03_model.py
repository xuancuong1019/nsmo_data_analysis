"""Mô hình: hồi quy tuyến tính mở rộng đa thức trong sklearn Pipeline."""
import joblib

import config
import s01_raw_data as s01
import s02_preprocess as s02


def make_pipeline(degree):
    """Bước học tham số (scale, One-Hot) nằm trong Pipeline để chỉ fit trên train, tránh rò rỉ.

    Vào: degree (int), bậc đa thức cho config.FEATURES_POLY
    Ra:  Pipeline chưa fit
    """
    # TODO import: ColumnTransformer, Pipeline (hoặc make_pipeline của sklearn, nhớ tránh trùng tên),
    #              StandardScaler, PolynomialFeatures, OneHotEncoder, LinearRegression
    # TODO ColumnTransformer:
    #   config.FEATURES_POLY -> StandardScaler -> PolynomialFeatures(degree, include_bias=False)
    #   config.FEATURES_NUM  -> StandardScaler
    #   config.FEATURES_CAT  -> OneHotEncoder(drop="first", handle_unknown="ignore")
    # TODO nối với LinearRegression; D6.2 nếu log target: bọc bằng TransformedTargetRegressor
    #      với func=np.log1p, inverse_func=np.expm1 (lambda làm joblib.dump lỗi pickle)
    raise NotImplementedError("make_pipeline")


def evaluate(y, y_hat):
    """MAE/RMSE theo MW, MAPE theo %, R^2 so với dự đoán bằng trung bình.

    Vào: y, y_hat cùng độ dài. Ra: dict {"MAE", "RMSE", "MAPE", "R2"}
    """
    # TODO dùng sklearn.metrics. Lưu ý: mean_absolute_percentage_error trả tỉ lệ, nhân 100 để ra %
    raise NotImplementedError("evaluate")


def select_degree(dev, degrees):
    """k-fold theo năm: mỗi năm lần lượt làm validation, không xáo trộn các ngày liền kề.

    Vào: dev = các dòng abt trước config.TEST_YEAR (cột date kiểu datetime); degrees = list[int]
    Ra:  DataFrame index = degree, đúng 2 cột ["train", "val"]: cùng MỘT độ đo, cùng đơn vị,
         trung bình các fold (main vẽ hai cột này trên chung một trục y)
    """
    # TODO chọn độ đo (vd RMSE)
    # TODO D6.1: với mỗi degree, mỗi năm trong dev["date"].dt.year.unique():
    #   fit make_pipeline(degree) trên các năm còn lại, evaluate trên train và trên năm đó
    #   (việc chọn bậc từ bảng kết quả do nhóm quyết định ở main)
    raise NotImplementedError("select_degree")


def save_model(model):
    """joblib lưu nguyên Pipeline đã fit, gồm cả scaler và encoder."""
    config.MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, config.MODEL_DIR / "model.joblib")


def load_model():
    """Nạp Pipeline đã fit để predict mà không cần train lại."""
    return joblib.load(config.MODEL_DIR / "model.joblib")


def predict_manual(model, date, region, **weather):
    """Dựng 1 dòng đầu vào bằng đúng các hàm tạo biến lúc huấn luyện, rồi predict.

    Vào: date "YYYY-MM-DD"; region thuộc config.REGIONS; weather = đúng các key của s02.DAILY_AGG_RULES
    Ra:  float, đỉnh phụ tải dự đoán (MW)
    """
    # Kiểm tra trước: OneHotEncoder(handle_unknown="ignore") sẽ không báo lỗi khi gõ sai vùng
    assert region in config.REGIONS, f"region phải thuộc {config.REGIONS}, nhận {region!r}"
    missing = sorted(set(s02.DAILY_AGG_RULES) - set(weather))
    extra = sorted(set(weather) - set(s02.DAILY_AGG_RULES))
    assert not missing and not extra, f"Tham số thời tiết thiếu: {missing}, thừa: {extra}"

    row = s01.make_calendar_features(date, date)
    row = s02.make_features(row.assign(region=region, **weather))
    features = config.FEATURES_NUM + config.FEATURES_POLY + config.FEATURES_CAT
    X = row[features]
    assert not X.isna().any().any(), f"Đầu vào có NaN: {X.columns[X.isna().any()].tolist()}"
    return float(model.predict(X)[0])
