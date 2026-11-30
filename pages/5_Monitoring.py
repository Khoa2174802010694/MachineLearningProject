"""Giám sát và cảnh báo thiết bị — Smart Maintenance Planning."""
import streamlit as st
st.set_page_config(page_title='Giám sát và cảnh báo thiết bị', page_icon="⚙️", layout="wide")
from src.app_shared import *  # shared model, configuration, database helpers and UI functions
from src.navigation import render_navigation

apply_shared_theme()
render_navigation('Giám sát & cảnh báo', related=None)

st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)


st.markdown("""
<div class="sm-hero">
  <div class="sm-kicker">SMART MAINTENANCE PLANNING · LIVE OPERATIONS</div>
  <div class="sm-hero-title">Giám sát & cảnh báo thiết bị</div>
  <div class="sm-hero-sub">Theo dõi kết quả dự đoán mới nhất, nhận diện thiết bị cần chú ý và chuyển cảnh báo thành yêu cầu kiểm tra bảo trì.</div>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------
# 1. LẤY DỮ LIỆU
# -------------------------------------------------

all_machines = get_all_machines()
all_history = get_prediction_history(limit=1000)

if not all_history:
    st.info(
        "Chưa có dữ liệu dự đoán. "
        "Hãy thực hiện dự đoán để bắt đầu giám sát thiết bị."
    )

else:

    history_df = pd.DataFrame([
        dict(record) for record in all_history
    ])

    # Chuyển kiểu dữ liệu để tính toán và hiển thị
    history_df["failure_probability"] = pd.to_numeric(
        history_df["failure_probability"],
        errors="coerce"
    )

    history_df["predicted_failure"] = pd.to_numeric(
        history_df["predicted_failure"],
        errors="coerce"
    )

    # -------------------------------------------------
    # 2. LẤY LẦN DỰ ĐOÁN GẦN NHẤT CỦA TỪNG THIẾT BỊ
    # -------------------------------------------------

    machine_history = history_df[
        history_df["machine_id"].notna()
    ].copy()

    machine_history = machine_history.sort_values(
        ["created_at", "id"],
        ascending=[False, False]
    )

    latest_by_machine = machine_history.drop_duplicates(
        subset=["machine_id"],
        keep="first"
    )

    # -------------------------------------------------
    # 3. THỐNG KÊ
    # -------------------------------------------------

    monitored_count = len(latest_by_machine)

    risky_count = int(
        (latest_by_machine["predicted_failure"] == 1).sum()
    )

    normal_count = monitored_count - risky_count

    unassigned_count = int(
        history_df["machine_id"].isna().sum()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Thiết bị có lịch sử",
        monitored_count
    )

    col2.metric(
        "Có nguy cơ hỏng",
        risky_count
    )

    col3.metric(
        "Chưa phát hiện nguy cơ",
        normal_count
    )

    col4.metric(
        "Dự đoán thử nghiệm",
        unassigned_count
    )

    st.divider()

    # -------------------------------------------------
    alert_tab, latest_tab, history_tab = st.tabs([
        "⚠️ Cảnh báo & xử lý",
        "◈ Tình trạng thiết bị",
        "▤ Lịch sử dự đoán",
    ])

with alert_tab:
        # 4. DANH SÁCH CẢNH BÁO
        # -------------------------------------------------

        st.subheader("Danh sách thiết bị cần chú ý")

        risky_devices = latest_by_machine[
            latest_by_machine["predicted_failure"] == 1
        ].copy()

        if not risky_devices.empty:

            risky_display = pd.DataFrame({
                "Mã thiết bị": risky_devices["machine_code"],
                "Tên thiết bị": risky_devices["machine_name"],
                "Xác suất hỏng (%)": (
                    risky_devices["failure_probability"] * 100
                ).round(2),
                "Threshold": risky_devices["threshold"],
                "Thời điểm dự đoán": risky_devices["created_at"],
                "Trạng thái dự đoán": "Có nguy cơ hỏng"
            })

            st.error(
                f"Phát hiện {len(risky_devices)} thiết bị "
                "có kết quả dự đoán thuộc nhóm nguy cơ hỏng."
            )

            st.dataframe(
                risky_display,
                width="stretch",
                hide_index=True
            )

            st.caption(
                "Đây là cảnh báo dựa trên kết quả mô hình. "
                "Cần kiểm tra thực tế trước khi quyết định bảo trì."
            )

            # -------------------------------------------------
            # 4A. TẠO PHIẾU BẢO TRÌ TRỰC TIẾP TỪ CẢNH BÁO
            # -------------------------------------------------

            st.markdown("#### Tạo phiếu bảo trì từ cảnh báo")

            risky_machine_ids = [
                int(value) for value in risky_devices["machine_id"].tolist()
            ]

            selected_risky_machine_id = st.selectbox(
                "Chọn thiết bị cần kiểm tra",
                options=risky_machine_ids,
                format_func=lambda machine_id: next(
                    (
                        f'{row["machine_code"]} - {row["machine_name"]}'
                        for _, row in risky_devices.iterrows()
                        if int(row["machine_id"]) == machine_id
                    ),
                    str(machine_id)
                ),
                key="alert_maintenance_machine"
            )

            selected_risky_machine = get_machine_by_id(
                selected_risky_machine_id
            )

            with st.form("create_maintenance_from_alert_form"):
                alert_title = st.text_input(
                    "Tiêu đề phiếu",
                    value="Kiểm tra thiết bị có cảnh báo nguy cơ hỏng"
                )

                alert_description = st.text_area(
                    "Nội dung cần kiểm tra",
                    value=(
                        "Thiết bị có kết quả dự đoán thuộc nhóm nguy cơ hỏng. "
                        "Cần kiểm tra thực tế và xác minh tình trạng vận hành."
                    )
                )

                alert_col1, alert_col2 = st.columns(2)

                with alert_col1:
                    alert_priority = st.selectbox(
                        "Mức ưu tiên",
                        ["medium", "high", "critical"],
                        index=1,
                        format_func=lambda value: {
                            "medium": "Trung bình",
                            "high": "Cao",
                            "critical": "Khẩn cấp"
                        }[value]
                    )

                with alert_col2:
                    alert_scheduled_date = st.date_input(
                        "Ngày dự kiến kiểm tra",
                        value=date.today(),
                        key="alert_maintenance_date"
                    )

                create_from_alert = st.form_submit_button(
                    "Tạo phiếu bảo trì",
                    width="stretch"
                )

            if create_from_alert:
                if not alert_title.strip():
                    st.error("Vui lòng nhập tiêu đề phiếu bảo trì.")
                elif selected_risky_machine is None:
                    st.error("Không tìm thấy hồ sơ thiết bị đã chọn.")
                else:
                    try:
                        new_record_id = add_maintenance_record(
                            machine_id=selected_risky_machine_id,
                            title=alert_title.strip(),
                            description=alert_description or None,
                            priority=alert_priority,
                            scheduled_date=alert_scheduled_date.isoformat()
                        )
                        st.success(
                            f"Đã tạo phiếu bảo trì #{new_record_id} "
                            f"cho {selected_risky_machine['machine_code']}."
                        )
                        st.rerun()
                    except Exception as error:
                        st.error(
                            f"Không thể tạo phiếu bảo trì: {error}"
                        )

        else:
            st.success(
                "Chưa có thiết bị nào được phân loại vào nhóm nguy cơ "
                "hỏng theo lần dự đoán gần nhất."
            )

        st.divider()

        # -------------------------------------------------
with latest_tab:
        # 5. TÌNH TRẠNG DỰ ĐOÁN GẦN NHẤT CỦA THIẾT BỊ
        # -------------------------------------------------

        st.subheader("Tình trạng dự đoán gần nhất")

        if not latest_by_machine.empty:

            latest_display = pd.DataFrame({
                "Mã thiết bị": latest_by_machine["machine_code"],
                "Tên thiết bị": latest_by_machine["machine_name"],
                "Xác suất hỏng (%)": (
                    latest_by_machine["failure_probability"] * 100
                ).round(2),
                "Kết quả": latest_by_machine[
                    "predicted_failure"
                ].map({
                    0: "Bình thường",
                    1: "Có nguy cơ hỏng"
                }),
                "Threshold": latest_by_machine["threshold"],
                "Thời điểm": latest_by_machine["created_at"]
            })

            st.dataframe(
                latest_display,
                width="stretch",
                hide_index=True
            )

        else:
            st.info(
                "Chưa có thiết bị đăng ký nào có lịch sử dự đoán."
            )

        st.divider()

        # -------------------------------------------------
with history_tab:
        # 6. LỊCH SỬ DỰ ĐOÁN TOÀN HỆ THỐNG
        # -------------------------------------------------

        st.subheader("Lịch sử dự đoán toàn hệ thống")

        history_display = pd.DataFrame({
            "Thời gian": history_df["created_at"],
            "Mã thiết bị": history_df["machine_code"].fillna(
                "Không gắn thiết bị"
            ),
            "Tên thiết bị": history_df["machine_name"].fillna(
                "Dự đoán thử nghiệm"
            ),
            "Xác suất hỏng (%)": (
                history_df["failure_probability"] * 100
            ).round(2),
            "Kết quả": history_df["predicted_failure"].map({
                0: "Bình thường",
                1: "Có nguy cơ hỏng"
            }),
            "Threshold": history_df["threshold"],
            "Nguồn": history_df["source"]
        })

        st.dataframe(
            history_display,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Trang giám sát sử dụng tối đa 1.000 bản ghi dự đoán gần nhất."
        )

st.markdown(r"""
<style>
/* Monitoring page: final contrast override for Streamlit alert variants. */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] > div > div,
[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [role="alert"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: #17283d !important;
    background-color: #17283d !important;
    background-image: none !important;
    border-color: #405873 !important;
    color: #f2f6fb !important;
    opacity: 1 !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] li,
[data-testid="stAlert"] a,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: #f2f6fb !important;
    -webkit-text-fill-color: #f2f6fb !important;
    opacity: 1 !important;
    text-shadow: none !important;
}
[data-testid="stAlert"] svg,
[data-testid="stAlert"] svg *,
[data-testid="stAlert"] path {
    color: #ffc15c !important;
    fill: #ffc15c !important;
    stroke: #ffc15c !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stDateInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #0d1826 !important;
    color: #f2f6fb !important;
    -webkit-text-fill-color: #f2f6fb !important;
    border-color: #405873 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-baseweb="popover"], [data-baseweb="menu"], [role="option"] {
    color: #f2f6fb !important;
}
[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: #f4a62a !important;
    color: #111d2d !important;
    -webkit-text-fill-color: #111d2d !important;
    border: 1px solid #f4a62a !important;
    opacity: 1 !important;
}
[data-testid="stButton"] button[kind="secondary"],
[data-testid="stFormSubmitButton"] button[kind="secondary"] {
    background: #1a2b40 !important;
    color: #edf3fa !important;
    -webkit-text-fill-color: #edf3fa !important;
    border: 1px solid #405873 !important;
}
</style>
""", unsafe_allow_html=True)
