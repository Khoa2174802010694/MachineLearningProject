"""
Risk Assessment dashboard - Modern Industrial SaaS edition.

Destination:
    pages/3_Risk_Assessment.py

Business logic retained:
- SQLite risk profiles remain the source of configured impact/criticality.
- Latest saved machine inputs are used for inference.
- Ranking and SHAP use the same tuned model.
- Expected Loss = failure probability * configured failure impact.
- No historical prediction rows are modified.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from src.database import get_connection, get_all_machines
from src.risk_profiles import (
    get_risk_profile,
    get_machines_for_risk_assessment,
    get_unconfigured_machines,
    save_risk_profile,
)
from src.risk_explanation import (
    explain_machine_risk,
    predict_failure_probabilities,
)


st.set_page_config(
    page_title="Risk Assessment | Smart Maintenance Planning",
    page_icon="📊",
    layout="wide",
)

from src.navigation import render_navigation
render_navigation('Đánh giá rủi ro')





# ---------------------------------------------------------------------
# Modern Industrial SaaS styling
# ---------------------------------------------------------------------

st.markdown('\n<style>\n:root{--bg:#0b1220;--panel:#111d2d;--panel2:#162438;--line:#293b50;--ink:#edf3fa;--muted:#91a5bb;--amber:#f4a62a;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#0b1220!important;color:#edf3fa!important;}\n.block-container{max-width:1600px;padding:1.25rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#edf3fa!important;}\np,[data-testid="stMarkdownContainer"] p{color:#b5c3d2;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#91a5bb!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,\n[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,\n[data-testid="stFileUploader"] label{color:#c4d0dd!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,\n[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{\n background:#0d1826!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border-color:#3a5068!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#8295aa!important;-webkit-text-fill-color:#8295aa!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#142236!important;color:#edf3fa!important;}\n[role="option"]:hover{background:#243a52!important;}\n[data-testid="stTabs"] [role="tab"]{color:#aebed0!important;font-weight:800!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffbd55!important;border-bottom-color:#f4a62a!important;}\n[data-testid="stForm"]{background:#111d2d!important;border:1px solid #293b50!important;border-radius:14px!important;padding:17px!important;}\n[data-testid="stMetric"]{background:#142236!important;border:1px solid #293b50!important;border-radius:12px!important;padding:12px!important;}\n[data-testid="stMetricLabel"]{color:#91a5bb!important;}\n[data-testid="stMetricValue"]{color:#f4f7fb!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #293b50!important;border-radius:12px;overflow:hidden;}\n[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #31445a!important;border-radius:12px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#dce6f2!important;}\n[data-testid="stFormSubmitButton"] button,[data-testid="stButton"] button{border-radius:9px!important;font-weight:800!important;}\n[data-testid="stFormSubmitButton"] button[kind="primary"],[data-testid="stButton"] button[kind="primary"]{\n background:#f4a62a!important;color:#101b2a!important;-webkit-text-fill-color:#101b2a!important;border-color:#f4a62a!important;opacity:1!important;}\n[data-testid="stFormSubmitButton"] button[kind="secondary"],[data-testid="stButton"] button[kind="secondary"]{\n background:#162438!important;color:#e7eef6!important;border:1px solid #3a5068!important;}\n[data-testid="stAlert"]{background:#18283a!important;border:1px solid #354b63!important;border-radius:10px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#dce6f2!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 55%,#253c50 100%);\n border:1px solid #31465d;border-radius:20px;padding:27px 30px;margin:0 0 18px;box-shadow:0 18px 50px #0005;}\n.sm-kicker{color:#ffbd55!important;font-size:10px;font-weight:900;letter-spacing:2.1px;text-transform:uppercase;}\n.sm-hero-title{color:#fff!important;font-size:clamp(27px,3vw,39px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{color:#c1cedc!important;font-size:13px;line-height:1.65;max-width:850px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#e9f0f7;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:17px;width:3px;background:#f4a62a;border-radius:4px;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}}\n</style>\n', unsafe_allow_html=True)

st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def _load_latest_machine_inputs(machine_id: int) -> tuple[dict | None, str | None]:
    """Return original six model inputs from the latest prediction row."""
    query = """
        SELECT
            m.machine_type,
            p.air_temperature,
            p.process_temperature,
            p.rotational_speed,
            p.torque,
            p.tool_wear,
            p.created_at
        FROM machines AS m
        JOIN prediction_history AS p
            ON p.id = (
                SELECT p2.id
                FROM prediction_history AS p2
                WHERE p2.machine_id = m.id
                ORDER BY p2.created_at DESC, p2.id DESC
                LIMIT 1
            )
        WHERE m.id = ?
    """
    with get_connection() as connection:
        row = connection.execute(query, (int(machine_id),)).fetchone()

    if row is None:
        return None, None

    return {
        "Type": row["machine_type"],
        "Air temperature [K]": float(row["air_temperature"]),
        "Process temperature [K]": float(row["process_temperature"]),
        "Rotational speed [rpm]": float(row["rotational_speed"]),
        "Torque [Nm]": float(row["torque"]),
        "Tool wear [min]": float(row["tool_wear"]),
    }, row["created_at"]


def _format_money(value: float, currency: str) -> str:
    return f"{value:,.0f} {currency}"


def _format_feature_value(value) -> str:
    if pd.isna(value):
        return "N/A"
    if isinstance(value, (int, float)):
        return f"{value:,.4f}".rstrip("0").rstrip(".")
    return str(value)


def _criticality_label(level: int) -> str:
    labels = {
        1: "Rất thấp",
        2: "Thấp",
        3: "Trung bình",
        4: "Cao",
        5: "Rất cao",
    }
    return labels.get(int(level), str(level))


def _load_assessment_rows() -> pd.DataFrame:
    """Build ranking from risk profiles and latest inputs using tuned model."""
    profile_rows = get_machines_for_risk_assessment()
    if not profile_rows:
        return pd.DataFrame()

    records = []
    feature_rows = []

    for row in profile_rows:
        machine_id = int(row["machine_id"])
        features, prediction_time = _load_latest_machine_inputs(machine_id)
        if features is None:
            continue

        records.append({
            "machine_id": machine_id,
            "machine_code": row["machine_code"],
            "machine_name": row["machine_name"],
            "criticality_level": int(row["criticality_level"]),
            "failure_impact": float(row["failure_impact"]),
            "currency_unit": str(row["currency_unit"]),
            "prediction_created_at": prediction_time,
        })
        feature_rows.append(features)

    if not records:
        return pd.DataFrame()

    probabilities = predict_failure_probabilities(pd.DataFrame(feature_rows))

    for record, probability in zip(records, probabilities):
        probability = float(probability)
        record["failure_probability"] = probability
        record["predicted_failure"] = int(probability >= 0.38)
        record["expected_loss"] = probability * record["failure_impact"]

    result = pd.DataFrame(records).sort_values(
        ["expected_loss", "failure_probability"],
        ascending=[False, False],
    ).reset_index(drop=True)
    result.insert(0, "priority_rank", range(1, len(result) + 1))
    return result


def _metric_card(label: str, value: str, note: str, accent: str) -> None:
    st.markdown(
        f"""
        <div class="sm-card sm-accent-{accent}">
            <div class="sm-card-label">{label}</div>
            <div class="sm-card-value">{value}</div>
            <div class="sm-card-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_shap_chart(contributions: pd.DataFrame) -> None:
    """Render signed horizontal SHAP bars, positive and negative separately."""
    chart_data = contributions.copy()
    chart_data = chart_data.sort_values("shap_value", ascending=True)

    fig, ax = plt.subplots(figsize=(10, max(3.5, 0.48 * len(chart_data))))
    fig.patch.set_facecolor("#111D2D")
    ax.set_facecolor("#111D2D")

    values = chart_data["shap_value"].astype(float).to_numpy()
    labels = chart_data["display_name"].astype(str).to_list()
    bar_colors = ["#D99018" if value >= 0 else "#2563EB" for value in values]

    ax.barh(labels, values, color=bar_colors, height=0.62)
    ax.axvline(0, color="#71859B", linewidth=1.0)
    ax.set_xlabel("SHAP value · tác động lên đầu ra mô hình", color="#91A5BB")
    ax.tick_params(axis="y", labelsize=9, colors="#C4D0DD")
    ax.tick_params(axis="x", labelsize=8, colors="#91A5BB")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="x", linestyle="--", alpha=0.22)
    ax.set_axisbelow(True)

    for index, value in enumerate(values):
        offset = 0.012 if value >= 0 else -0.012
        alignment = "left" if value >= 0 else "right"
        ax.text(
            value + offset,
            index,
            f"{value:+.4f}",
            va="center",
            ha=alignment,
            fontsize=8,
            color="#C4D0DD",
        )

    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------

st.markdown("""
<div class="sm-hero">
  <div class="sm-kicker">Smart Maintenance Planning · Risk Intelligence</div>
  <div class="sm-hero-title">Đánh giá và ưu tiên rủi ro</div>
  <div class="sm-hero-sub">Xác định thiết bị cần ưu tiên bảo trì dựa trên xác suất hỏng, mức độ ảnh hưởng và giải thích từ mô hình học máy.</div>
</div>
""", unsafe_allow_html=True)
st.markdown(
    '<div class="sm-info"><b>Phương pháp:</b> Xác suất được tính bằng XGBoost đã chọn '
    'trên thông số của lần dự đoán gần nhất. Expected Loss = xác suất hỏng × thiệt hại '
    'ước tính do người quản lý cấu hình. Dữ liệu lịch sử SQLite không bị ghi đè.</div>',
    unsafe_allow_html=True,
)

machines = get_all_machines(include_inactive=False)
if not machines:
    st.warning("Chưa có thiết bị đang được theo dõi trong hệ thống.")
    st.stop()


# ---------------------------------------------------------------------
# 1. Risk profile setup
# ---------------------------------------------------------------------

st.markdown('<div class="sm-section">01 · HỒ SƠ RỦI RO THIẾT BỊ</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sm-section-caption">Khai báo mức độ quan trọng và thiệt hại giả định nếu thiết bị ngừng hoạt động.</div>',
    unsafe_allow_html=True,
)

machine_options = {
    int(machine["id"]): f'{machine["machine_code"]} · {machine["machine_name"]}'
    for machine in machines
}

with st.container(border=True):
    selected_profile_machine_id = st.selectbox(
        "Thiết bị cần cấu hình",
        options=list(machine_options.keys()),
        format_func=lambda machine_id: machine_options[machine_id],
        key="risk_profile_machine",
    )

    existing_profile = get_risk_profile(selected_profile_machine_id)
    if existing_profile:
        default_criticality = int(existing_profile["criticality_level"])
        default_impact = float(existing_profile["failure_impact"])
        default_currency = str(existing_profile["currency_unit"])
    else:
        default_criticality, default_impact, default_currency = 3, 0.0, "VND"

    with st.form("risk_profile_form"):
        c1, c2, c3 = st.columns([1, 1.35, 0.8])
        with c1:
            criticality = st.selectbox(
                "Mức độ quan trọng",
                options=[1, 2, 3, 4, 5],
                index=default_criticality - 1,
                format_func=lambda value: f"{value} · {_criticality_label(value)}",
            )
        with c2:
            failure_impact = st.number_input(
                "Thiệt hại ước tính nếu máy hỏng",
                min_value=0.0,
                value=default_impact,
                step=1_000_000.0,
                help="Đây là giả định vận hành do người quản lý nhập, không phải nhãn từ AI4I.",
            )
        with c3:
            currency_options = ["VND", "USD", "EUR"]
            currency_unit = st.selectbox(
                "Đơn vị tiền tệ",
                options=currency_options,
                index=currency_options.index(default_currency)
                if default_currency in currency_options else 0,
            )

        save_col, help_col = st.columns([1, 2.8])
        with save_col:
            submitted = st.form_submit_button(
                "Lưu hồ sơ rủi ro",
                type="primary",
                width="stretch",
            )
        with help_col:
            st.caption("Hồ sơ được lưu riêng cho từng thiết bị và có thể cập nhật sau.")

        if submitted:
            try:
                save_risk_profile(
                    machine_id=selected_profile_machine_id,
                    criticality_level=criticality,
                    failure_impact=failure_impact,
                    currency_unit=currency_unit,
                )
                st.success("Đã lưu hồ sơ rủi ro.")
                st.rerun()
            except Exception as error:
                st.error(f"Không thể lưu hồ sơ: {error}")

unconfigured = get_unconfigured_machines()
if unconfigured:
    st.markdown(
        f'<div class="sm-warning"><b>{len(unconfigured)} thiết bị chưa có hồ sơ rủi ro.</b> '
        'Các thiết bị này chưa được đưa vào bảng xếp hạng cho đến khi được cấu hình.</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# 2. Ranking
# ---------------------------------------------------------------------

st.divider()
st.markdown('<div class="sm-section">02 · XẾP HẠNG RỦI RO</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sm-section-caption">Danh sách được sắp xếp theo Expected Loss giảm dần. '
    'Ngưỡng phân loại dự đoán của mô hình hiện tại là 0.38.</div>',
    unsafe_allow_html=True,
)

try:
    assessment_df = _load_assessment_rows()
except Exception as error:
    st.error(f"Không thể tính toán bảng xếp hạng: {error}")
    st.stop()

if assessment_df.empty:
    st.info(
        "Chưa có thiết bị nào đồng thời có hồ sơ rủi ro và lịch sử dự đoán. "
        "Hãy cấu hình hồ sơ và thực hiện dự đoán cho thiết bị trước."
    )
    st.stop()

currencies = sorted(assessment_df["currency_unit"].dropna().unique().tolist())
if len(currencies) > 1:
    st.warning(
        "Các hồ sơ đang dùng nhiều đơn vị tiền tệ. Không cộng gộp Expected Loss "
        "giữa các đơn vị tiền tệ khác nhau."
    )

highest_risk = assessment_df.iloc[0]
evaluated_count = len(assessment_df)
positive_count = int((assessment_df["predicted_failure"] == 1).sum())
max_probability = float(assessment_df["failure_probability"].max())

k1, k2, k3, k4 = st.columns(4)
with k1:
    _metric_card("THIẾT BỊ ĐÃ ĐÁNH GIÁ", f"{evaluated_count}", "Có hồ sơ và dữ liệu dự đoán", "blue")
with k2:
    _metric_card("DỰ ĐOÁN DƯƠNG", f"{positive_count}", "Theo ngưỡng xác suất 0.38", "amber")
with k3:
    _metric_card("XÁC SUẤT CAO NHẤT", f"{max_probability * 100:.2f}%", "Trong nhóm thiết bị đã đánh giá", "red")
with k4:
    _metric_card("ƯU TIÊN CAO NHẤT", str(highest_risk["machine_code"]), "Theo Expected Loss", "teal")

st.markdown("")

# Compact visual comparison of Expected Loss, separated by currency.
if len(currencies) == 1:
    chart_df = assessment_df[["machine_code", "expected_loss"]].set_index("machine_code")
    st.markdown("**So sánh Expected Loss giữa các thiết bị**")
    st.bar_chart(
        chart_df,
        horizontal=True,
        color="#0F9D91",
        x_label="Expected Loss",
        y_label="Thiết bị",
    )
else:
    st.caption("Đã ẩn biểu đồ tổng hợp Expected Loss vì các thiết bị đang dùng đơn vị tiền tệ khác nhau.")

display_df = pd.DataFrame({
    "Ưu tiên": assessment_df["priority_rank"],
    "Mã thiết bị": assessment_df["machine_code"],
    "Tên thiết bị": assessment_df["machine_name"],
    "Mức quan trọng": assessment_df["criticality_level"].map(_criticality_label),
    "Xác suất hỏng (%)": (assessment_df["failure_probability"] * 100).round(2),
    "Thiệt hại giả định": assessment_df.apply(
        lambda row: _format_money(row["failure_impact"], row["currency_unit"]),
        axis=1,
    ),
    "Expected Loss": assessment_df.apply(
        lambda row: _format_money(row["expected_loss"], row["currency_unit"]),
        axis=1,
    ),
    "Dữ liệu gần nhất": assessment_df["prediction_created_at"],
})
st.dataframe(display_df, width="stretch", hide_index=True)
st.caption(
    "Expected Loss là tổn thất kỳ vọng theo kịch bản giả định, không phải thiệt hại chắc chắn. "
    "Không cộng tổng các giá trị nếu khác đơn vị tiền tệ."
)


# ---------------------------------------------------------------------
# 3. Selected machine explanation
# ---------------------------------------------------------------------

st.divider()
st.markdown('<div class="sm-section">03 · GIẢI THÍCH DỰ ĐOÁN · SHAP</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sm-section-caption">Xem xác suất hỏng và các đặc trưng đang đẩy đầu ra mô hình tăng hoặc giảm.</div>',
    unsafe_allow_html=True,
)

ranked_options = {
    int(row["machine_id"]): f'{row["machine_code"]} · {row["machine_name"]}'
    for _, row in assessment_df.iterrows()
}
selected_machine_id = st.selectbox(
    "Thiết bị cần phân tích",
    options=list(ranked_options.keys()),
    format_func=lambda machine_id: ranked_options[machine_id],
    key="risk_explanation_machine",
)

selected_row = assessment_df[
    assessment_df["machine_id"] == selected_machine_id
].iloc[0]
machine_inputs, prediction_time = _load_latest_machine_inputs(selected_machine_id)

if machine_inputs is None:
    st.error("Không tìm thấy thông số của lần dự đoán gần nhất.")
else:
    header_col, time_col = st.columns([1, 2])
    with header_col:
        st.markdown(f"**{selected_row['machine_code']}**")
        st.caption(str(selected_row["machine_name"]))
    with time_col:
        st.caption(f"Dữ liệu đầu vào gần nhất (giờ Việt Nam): {prediction_time}")

    with st.expander("Xem 6 thông số đầu vào"):
        input_display = pd.DataFrame({
            "Thông số": list(machine_inputs.keys()),
            "Giá trị": [_format_feature_value(value) for value in machine_inputs.values()],
        })
        st.dataframe(input_display, width="stretch", hide_index=True)

    try:
        explanation = explain_machine_risk(
            machine_features=machine_inputs,
            failure_impact=float(selected_row["failure_impact"]),
            top_n=8,
        )

        probability_difference = abs(
            explanation["failure_probability"]
            - float(selected_row["failure_probability"])
        )
        if probability_difference > 1e-8:
            st.warning(
                "Xác suất giải thích và xác suất xếp hạng không khớp. "
                "Kiểm tra phiên bản mô hình hoặc dữ liệu đầu vào."
            )

        st.markdown("")
        e1, e2, e3 = st.columns(3)
        with e1:
            _metric_card(
                "XÁC SUẤT HỎNG",
                f"{explanation['failure_probability'] * 100:.2f}%",
                "Đầu ra XGBoost đã chọn",
                "red" if explanation["failure_probability"] >= 0.38 else "teal",
            )
        with e2:
            _metric_card(
                "EXPECTED LOSS",
                _format_money(explanation["expected_loss"], selected_row["currency_unit"]),
                "Xác suất × thiệt hại giả định",
                "amber",
            )
        with e3:
            prediction_label = (
                "Có nguy cơ hỏng"
                if explanation["predicted_failure"] == 1
                else "Chưa vượt ngưỡng"
            )
            _metric_card(
                "PHÂN LOẠI MÔ HÌNH",
                prediction_label,
                "Ngưỡng phân loại 0.38",
                "red" if explanation["predicted_failure"] == 1 else "teal",
            )

        st.markdown("#### Các yếu tố đóng góp vào dự đoán")
        contributions = explanation["top_contributions"].copy()
        label_map = {
            "num__Air temperature [K]": "Nhiệt độ không khí (K)",
            "num__Process temperature [K]": "Nhiệt độ quy trình (K)",
            "num__Rotational speed [rpm]": "Tốc độ quay (rpm)",
            "num__Torque [Nm]": "Mô-men xoắn (Nm)",
            "num__Tool wear [min]": "Độ mài mòn dụng cụ (min)",
            "cat__Type_L": "Loại máy L",
            "cat__Type_M": "Loại máy M",
            "cat__Type_H": "Loại máy H",
        }
        contributions["display_name"] = contributions["feature"].map(label_map).fillna(
            contributions["feature"]
        )
        contributions["feature_value_display"] = contributions["feature_value"].map(
            _format_feature_value
        )

        chart_col, detail_col = st.columns([1.25, 1])
        with chart_col:
            st.markdown("**Chiều tác động của từng đặc trưng**")
            _render_shap_chart(contributions)
            st.caption(
                "Cam: đóng góp theo hướng tăng raw margin (log-odds) của lớp hỏng. "
                "Xanh: đóng góp theo hướng giảm. SHAP không phải phần trăm xác suất."
            )
        with detail_col:
            st.markdown("**Chi tiết đặc trưng**")
            detail_df = pd.DataFrame({
                "Đặc trưng": contributions["display_name"].astype(str),
                "Giá trị": contributions["feature_value_display"].astype(str),
                "SHAP": contributions["shap_value"].round(5),
            })
            st.dataframe(detail_df, width="stretch", hide_index=True)

        positive_count = int((contributions["shap_value"] > 0).sum())
        negative_count = int((contributions["shap_value"] < 0).sum())
        st.caption(
            f"Có {positive_count} đặc trưng đóng góp theo hướng tăng và "
            f"{negative_count} đặc trưng theo hướng giảm trong danh sách hiển thị. "
            "SHAP giải thích hành vi mô hình, không chứng minh nguyên nhân vật lý."
        )

    except Exception as error:
        st.error(f"Không thể tạo giải thích SHAP: {error}")


# ---------------------------------------------------------------------
# Footer note
# ---------------------------------------------------------------------

st.divider()
st.caption(
    "SMART MAINTENANCE PLANNING · Risk Assessment | "
    "AI4I 2020 là bộ dữ liệu mô phỏng; thiệt hại kinh tế là giả định cấu hình."
)
