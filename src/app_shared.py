import os
import json
import hashlib
import joblib
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import date

from src.inference import (
    FEATURES, predict_with_threshold as run_prediction,
    validate_input_data,
)


from src.database import (
    get_connection,
    add_machine,
    get_all_machines,
    get_machine_by_id,
    update_machine,
    delete_machine,
    save_prediction,
    get_prediction_history,
    add_maintenance_record,
    get_maintenance_records,
    update_maintenance_record,
)



# =====================================================
# 1. CẤU HÌNH
# =====================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "ai4i2020.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "extended_winner_20261128_162850.pkl")
EXTENDED_CV_PATH = os.path.join(BASE_DIR, "outputs", "extended_model_cv_20261128_162850.csv")
OOF_THRESHOLD_PATH = os.path.join(BASE_DIR, "outputs", "extended_model_threshold_oof_20261128_162850.csv")

FEATURE_LABELS = {
    "Type": "Loại máy",
    "Air temperature [K]": "Nhiệt độ không khí (K)",
    "Process temperature [K]": "Nhiệt độ quy trình (K)",
    "Rotational speed [rpm]": "Tốc độ quay (rpm)",
    "Torque [Nm]": "Mô-men xoắn (Nm)",
    "Tool wear [min]": "Độ mài mòn dụng cụ (phút)"
}

MODEL_LABELS = {
    "Logistic Regression": "Hồi quy Logistic",
    "KNN": "K-Nearest Neighbors",
    "Decision Tree": "Cây quyết định",
    "Random Forest": "Rừng ngẫu nhiên",
    "Gradient Boosting": "Gradient Boosting",
    "XGBoost": "XGBoost",
    "SVM": "Support Vector Machine"
}


# =====================================================
# INDUSTRIAL DARK UI - GIAO DIỆN CÔNG NGHIỆP
# =====================================================

def apply_shared_theme():
    st.markdown("""
    <style>
    :root {
        --sm-ink: #14243A;
        --sm-muted: #64748B;
        --sm-blue: #2563EB;
        --sm-teal: #0F9D91;
        --sm-amber: #D99018;
        --sm-red: #D84B55;
        --sm-line: #E2E8F0;
        --sm-surface: #FFFFFF;
        --sm-canvas: #F4F7FB;
    }
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: var(--sm-canvas) !important;
        color: var(--sm-ink) !important;
    }
    [data-testid="stSidebar"] {
        background: #12243A;
        border-right: 1px solid #243B56;
    }
    [data-testid="stSidebar"] * { color: #E7EEF7 !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #AFC2D8 !important;
    }
    .block-container {
        max-width: 1600px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }
    h1, h2, h3, h4 {
        color: var(--sm-ink) !important;
        letter-spacing: -.025em;
    }
    h1 {
        border-left: 5px solid var(--sm-blue);
        padding-left: .7rem;
    }
    h2, h3 {
        border-bottom: 1px solid var(--sm-line);
        padding-bottom: .45rem;
    }
    p, label, .stCaption,
    [data-testid="stMarkdownContainer"] {
        color: var(--sm-muted);
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--sm-line);
        border-top: 3px solid var(--sm-blue);
        border-radius: 13px;
        padding: 15px 17px;
        min-height: 112px;
        box-shadow: 0 3px 12px rgba(20, 36, 58, .045);
    }
    [data-testid="stMetricLabel"] { color: #64748B !important; }
    [data-testid="stMetricValue"] { color: #14243A !important; }
    [data-testid="stMetricDelta"] { color: #0F9D91 !important; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: #FFFFFF;
        border: 1px solid var(--sm-line);
        border-radius: 10px;
        overflow: hidden;
    }
    [data-testid="stForm"], [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid var(--sm-line);
        border-radius: 12px;
    }
    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border-color: #CBD5E1 !important;
        color: #14243A !important;
        border-radius: 8px !important;
    }
    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
        background: #2563EB !important;
        color: #FFFFFF !important;
        border: 1px solid #2563EB !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        min-height: 2.5rem;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover,
    .stDownloadButton > button:hover {
        background: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
        color: #FFFFFF !important;
    }
    div[role="radiogroup"] { gap: .45rem; }
    div[role="radiogroup"] label {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: .42rem .8rem;
        color: #334155 !important;
    }
    div[role="radiogroup"] label:has(input:checked) {
        background: #EAF2FF;
        border-color: #2563EB;
        color: #1D4ED8 !important;
    }
    [data-testid="stAlert"] { border-radius: 10px; }
    hr { border-color: #E2E8F0 !important; }
    [data-testid="stProgressBar"] > div > div > div > div {
        background: #2563EB !important;
    }
    header[data-testid="stHeader"] { background: transparent; }
    footer {visibility: hidden;}
    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        div[role="radiogroup"] { flex-wrap: wrap; }
    }
    </style>
    """, unsafe_allow_html=True)



# Đồng bộ biểu đồ với giao diện sáng của Risk Assessment / Maintenance Planning
plt.rcParams.update({
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#CBD5E1",
    "axes.labelcolor": "#64748B",
    "text.color": "#14243A",
    "xtick.color": "#64748B",
    "ytick.color": "#64748B",
    "grid.color": "#E2E8F0",
})


# =====================================================
# 2. TẢI MÔ HÌNH VÀ DỮ LIỆU
# =====================================================

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


@st.cache_data
def load_cv_comparison():
    return pd.read_csv(EXTENDED_CV_PATH)


@st.cache_data
def load_oof_threshold_results():
    return pd.read_csv(OOF_THRESHOLD_PATH)


@st.cache_data
def load_xgb_test_evaluation(_model, data_path, threshold):
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score, f1_score,
        roc_auc_score, average_precision_score, confusion_matrix,
    )

    raw = pd.read_csv(data_path)
    target = "Machine failure"
    drop_columns = ["UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"]
    X = raw.drop(columns=drop_columns + [target], errors="ignore")
    y = raw[target].astype(int)
    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    probabilities = _model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= threshold).astype(int)
    metrics = {
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions, zero_division=0),
        "Recall": recall_score(y_test, predictions, zero_division=0),
        "F1-score": f1_score(y_test, predictions, zero_division=0),
        "ROC-AUC": roc_auc_score(y_test, probabilities),
        "PR-AUC": average_precision_score(y_test, probabilities),
    }
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
    matrix_df = pd.DataFrame(
        matrix,
        index=["Thực tế: Bình thường", "Thực tế: Hỏng hóc"],
        columns=["Dự đoán: Bình thường", "Dự đoán: Hỏng hóc"],
    )
    return metrics, matrix_df


try:
    model = load_model()
    df = load_data()
    cv_comparison = load_cv_comparison()
    threshold_results = load_oof_threshold_results()
    PREDICTION_THRESHOLD = 0.38
    test_metrics, xgb_confusion_matrix = load_xgb_test_evaluation(
        model, DATA_PATH, PREDICTION_THRESHOLD
    )
except FileNotFoundError as error:
    st.error(f"Không tìm thấy tệp cần thiết: {error}")
    st.stop()
except Exception as error:
    st.error(f"Không thể tải dữ liệu hoặc mô hình: {error}")
    st.stop()


# =====================================================


# 4. HÀM HỖ TRỢ
# =====================================================

@st.cache_resource
def load_shap_explainer():
    from src.shap_explainer import load_shap_explainer as load_generic_shap
    return load_generic_shap(MODEL_PATH)


def show_local_explanation(input_df):
    """Explain one XGBoost prediction using SHAP on the model raw margin."""
    try:
        import shap

        explainer = load_shap_explainer()
        explanation = explainer.explain_instance(input_df)
        transformed = explainer.transform(input_df)

        contributions = explanation["contributions"]
        local_values = contributions["shap_value"].to_numpy(dtype=float)
        feature_names = contributions["feature"].astype(str).tolist()
        base_value = explanation["base_value"]

        if base_value is None:
            st.warning("Mô hình không cung cấp base value phù hợp để vẽ waterfall.")
            return

        local_explanation = shap.Explanation(
            values=local_values,
            base_values=float(base_value),
            data=transformed.loc[:, feature_names].to_numpy(dtype=float)[0],
            feature_names=feature_names,
        )

        st.subheader("Giải thích dự đoán bằng SHAP")
        st.caption(
            "Biểu đồ giải thích đóng góp của từng thông số vào raw margin "
            "(log-odds) của XGBoost. Đây không phải đóng góp trực tiếp vào "
            "phần trăm xác suất và không chứng minh quan hệ nhân quả."
        )

        shap.plots.waterfall(local_explanation, max_display=8, show=False)
        fig = plt.gcf()
        fig.set_size_inches(10, 6)
        fig.tight_layout()
        st.pyplot(fig, clear_figure=True, width="stretch")
        plt.close(fig)

    except Exception as error:
        st.warning(f"Chưa thể tạo giải thích SHAP cho mẫu này: {error}")



def risk_description(prediction, probability):
    if prediction == 1:
        return (
            "Mô hình xếp thiết bị vào nhóm có nguy cơ hỏng. "
            "Nên ưu tiên kiểm tra thông số vận hành và xác minh tình trạng thực tế."
        )
    return (
        "Mô hình chưa xếp thiết bị vào nhóm có nguy cơ hỏng tại ngưỡng "
        f"{PREDICTION_THRESHOLD:.2f}. Tiếp tục giám sát theo quy trình vận hành."
    )


def show_prediction_result(prediction, probability):
    st.subheader("Kết quả dự đoán")

    col1, col2 = st.columns(2)

    with col1:
        if prediction == 1:
            st.error("⚠️ CÓ NGUY CƠ HỎNG HÓC")
            st.write(
                "Mô hình phân loại thiết bị vào nhóm "
                "có nguy cơ hỏng hóc."
            )
        else:
            st.success("✅ THIẾT BỊ BÌNH THƯỜNG")
            st.write(
                "Mô hình phân loại thiết bị vào nhóm "
                "bình thường."
            )

    with col2:
        st.metric(
            "Điểm xác suất dự đoán hỏng",
            f"{probability * 100:.2f}%"
        )
        st.progress(float(probability))

    st.caption(f"Ngưỡng phân loại đang áp dụng: {PREDICTION_THRESHOLD:.2f}")
    st.info(risk_description(prediction, probability))

    st.caption(
        "Đây là xác suất do mô hình ước lượng, "
        "không phải xác nhận chắc chắn tình trạng "
        "thực tế của thiết bị."
    )




# =====================================================
# 5. HÀM ĐỐI CHIẾU TRƯỚC / SAU BẢO TRÌ
# =====================================================




def get_maintenance_comparison(record):
    """
    So sánh lần dự đoán gần nhất trước khi hoàn thành phiếu
    với lần dự đoán đầu tiên tại hoặc sau thời điểm hoàn thành.

    Các timestamp trong database đã được lưu theo UTC+7,
    vì vậy không cộng thêm múi giờ khi so sánh.
    """

    if not record or not record["completed_at"]:
        return None

    machine_id = int(record["machine_id"])

    machine_history = get_prediction_history(
        machine_id=machine_id,
        limit=1000
    )

    if not machine_history:
        return None

    history_df = pd.DataFrame([
        dict(row) for row in machine_history
    ])

    # created_at và completed_at đều đang là giờ Việt Nam (UTC+7).
    history_df["created_dt"] = pd.to_datetime(
        history_df["created_at"],
        errors="coerce"
    )

    completed_dt = pd.to_datetime(
        record["completed_at"],
        errors="coerce"
    )

    if pd.isna(completed_dt):
        return None

    history_df = history_df.dropna(subset=["created_dt"])

    # Lần dự đoán cuối cùng trước khi hoàn thành phiếu.
    before = history_df[
        history_df["created_dt"] < completed_dt
    ].sort_values(
        ["created_dt", "id"],
        ascending=[False, False]
    )

    if before.empty:
        return None

    # Lần dự đoán đầu tiên tại hoặc sau khi hoàn thành phiếu.
    after = history_df[
        history_df["created_dt"] >= completed_dt
    ].sort_values(
        ["created_dt", "id"],
        ascending=[True, True]
    )

    before_row = before.iloc[0]
    after_row = after.iloc[0] if not after.empty else None

    return {
        "before": before_row,
        "after": after_row,
        "delta": (
            float(after_row["failure_probability"])
            - float(before_row["failure_probability"])
            if after_row is not None else None
        )
    }





# =====================================================
# 6. TRANG TỔNG QUAN - DASHBOARD VẬN HÀNH
# =====================================================
