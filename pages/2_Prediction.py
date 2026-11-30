"""Phân hệ dự đoán: một máy, hàng loạt và so sánh mô hình."""
import streamlit as st
st.set_page_config(page_title="Dự đoán hỏng hóc | Smart Maintenance Planning", page_icon="🤖", layout="wide")
from src.app_shared import *
from src.navigation import render_navigation

apply_shared_theme()
render_navigation("Dự đoán hỏng hóc")



st.markdown('\n<style>\n:root{--bg:#0b1220;--panel:#111d2d;--panel2:#162438;--line:#293b50;--ink:#edf3fa;--muted:#91a5bb;--amber:#f4a62a;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#0b1220!important;color:#edf3fa!important;}\n.block-container{max-width:1600px;padding:1.25rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#edf3fa!important;}\np,[data-testid="stMarkdownContainer"] p{color:#b5c3d2;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#91a5bb!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,\n[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,\n[data-testid="stFileUploader"] label{color:#c4d0dd!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,\n[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{\n background:#0d1826!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border-color:#3a5068!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#8295aa!important;-webkit-text-fill-color:#8295aa!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#142236!important;color:#edf3fa!important;}\n[role="option"]:hover{background:#243a52!important;}\n[data-testid="stTabs"] [role="tab"]{color:#aebed0!important;font-weight:800!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffbd55!important;border-bottom-color:#f4a62a!important;}\n[data-testid="stForm"]{background:#111d2d!important;border:1px solid #293b50!important;border-radius:14px!important;padding:17px!important;}\n[data-testid="stMetric"]{background:#142236!important;border:1px solid #293b50!important;border-radius:12px!important;padding:12px!important;}\n[data-testid="stMetricLabel"]{color:#91a5bb!important;}\n[data-testid="stMetricValue"]{color:#f4f7fb!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #293b50!important;border-radius:12px;overflow:hidden;}\n[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #31445a!important;border-radius:12px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#dce6f2!important;}\n[data-testid="stFormSubmitButton"] button,[data-testid="stButton"] button{border-radius:9px!important;font-weight:800!important;}\n[data-testid="stFormSubmitButton"] button[kind="primary"],[data-testid="stButton"] button[kind="primary"]{\n background:#f4a62a!important;color:#101b2a!important;-webkit-text-fill-color:#101b2a!important;border-color:#f4a62a!important;opacity:1!important;}\n[data-testid="stFormSubmitButton"] button[kind="secondary"],[data-testid="stButton"] button[kind="secondary"]{\n background:#162438!important;color:#e7eef6!important;border:1px solid #3a5068!important;}\n[data-testid="stAlert"]{background:#18283a!important;border:1px solid #354b63!important;border-radius:10px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#dce6f2!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 55%,#253c50 100%);\n border:1px solid #31465d;border-radius:20px;padding:27px 30px;margin:0 0 18px;box-shadow:0 18px 50px #0005;}\n.sm-kicker{color:#ffbd55!important;font-size:10px;font-weight:900;letter-spacing:2.1px;text-transform:uppercase;}\n.sm-hero-title{color:#fff!important;font-size:clamp(27px,3vw,39px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{color:#c1cedc!important;font-size:13px;line-height:1.65;max-width:850px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#e9f0f7;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:17px;width:3px;background:#f4a62a;border-radius:4px;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}}\n</style>\n', unsafe_allow_html=True)

st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)
# Consistent high-contrast theme: aligned with Device Management page.
st.markdown("""
<style>
/* Global text hierarchy */
html, body, [class*="css"], .stApp { color:#edf3fa !important; }
h1,h2,h3,h4,h5,h6,
[data-testid="stHeading"] *,
[data-testid="stMarkdownContainer"] strong { color:#f2f6fb !important; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { color:#cbd6e2 !important; }
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * { color:#9aadc1 !important; }
[data-testid="stWidgetLabel"] *,
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label,
[data-testid="stFileUploader"] label { color:#d2dce7 !important; }

/* Inputs and select controls */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background:#0d1826 !important; color:#f2f6fb !important;
  -webkit-text-fill-color:#f2f6fb !important; border:1px solid #405873 !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
  color:#9aadc1 !important; -webkit-text-fill-color:#9aadc1 !important; opacity:1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * { color:#f2f6fb !important; }
[data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"] {
  background:#17283d !important; color:#f2f6fb !important;
}
[role="option"]:hover { background:#2a405b !important; }

/* Radio pills, tabs and expanders */
[data-testid="stRadio"] [role="radiogroup"] { gap:8px !important; }
[data-testid="stRadio"] label,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
  color:#dce6f2 !important; -webkit-text-fill-color:#dce6f2 !important;
}
[data-testid="stTabs"] [role="tab"] { color:#bdcad8 !important; font-weight:750 !important; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color:#ffc15c !important; border-bottom:2px solid #f4a62a !important;
}
[data-testid="stExpander"] {
  background:#111d2d !important; border:1px solid #344b64 !important; border-radius:14px !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * {
  background:#111d2d !important; color:#e5edf6 !important;
}
[data-testid="stForm"] {
  background:#111d2d !important; border:1px solid #344b64 !important;
  border-radius:15px !important; padding:18px !important;
}

/* Alerts: Streamlit defaults to pale backgrounds with pale text in this app.
   Force dark surfaces and readable text for info/success/warning/error. */
[data-testid="stAlert"] {
  background:#17283d !important; border:1px solid #405873 !important;
  border-radius:12px !important; color:#edf3fa !important; opacity:1 !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
  color:#edf3fa !important; -webkit-text-fill-color:#edf3fa !important; opacity:1 !important;
}
[data-testid="stAlert"] svg { fill:#ffc15c !important; color:#ffc15c !important; }

/* Buttons, including download buttons and disabled states */
[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button {
  border-radius:10px !important; font-weight:800 !important; min-height:2.5rem !important;
}
[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stDownloadButton"] button {
  background:#f4a62a !important; color:#101b2a !important;
  -webkit-text-fill-color:#101b2a !important; border:1px solid #f4a62a !important;
  opacity:1 !important;
}
[data-testid="stButton"] button[kind="secondary"],
[data-testid="stFormSubmitButton"] button[kind="secondary"] {
  background:#1a2b40 !important; color:#edf3fa !important;
  -webkit-text-fill-color:#edf3fa !important; border:1px solid #405873 !important;
}
[data-testid="stButton"] button:disabled,
[data-testid="stFormSubmitButton"] button:disabled {
  background:#26364a !important; color:#aebed0 !important;
  -webkit-text-fill-color:#aebed0 !important; opacity:1 !important;
}

/* File uploader drop zone */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
  background:#111d2d !important; border:1px dashed #526b85 !important;
  border-radius:12px !important;
}
[data-testid="stFileUploader"] section *,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] * {
  color:#dce6f2 !important; -webkit-text-fill-color:#dce6f2 !important;
}
[data-testid="stFileUploader"] button {
  background:#1a2b40 !important; color:#edf3fa !important;
  border:1px solid #526b85 !important;
}

/* Metrics and data tables */
[data-testid="stMetric"] {
  background:#162438 !important; border:1px solid #344b64 !important;
  border-radius:13px !important; padding:13px !important;
}
[data-testid="stMetricLabel"] { color:#a9bbce !important; }
[data-testid="stMetricValue"] { color:#fff !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
  background:#111d2d !important; border:1px solid #344b64 !important;
  border-radius:13px !important; overflow:hidden !important;
}
[data-testid="stDataFrame"] *, [data-testid="stTable"] * { color:#17283d; }
hr { border-color:#344b64 !important; }

/* Plotly / Matplotlib containers stay on the same dark canvas */
[data-testid="stPlotlyChart"], [data-testid="stPyplot"] {
  background:#111d2d !important; border:1px solid #293f56 !important;
  border-radius:13px !important; padding:8px !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="sm-hero">
  <div class="sm-kicker">Smart Maintenance Planning · Industrial Intelligence</div>
  <div class="sm-hero-title">Dự đoán hỏng hóc máy móc</div>
  <div class="sm-hero-sub">Phân tích tình trạng thiết bị bằng XGBoost, xử lý dữ liệu vận hành hàng loạt và đánh giá hiệu năng mô hình học máy.</div>
</div>
""", unsafe_allow_html=True)
mode = st.radio(
    "Chức năng dự đoán",
    ["Dự đoán một máy", "Dự đoán hàng loạt", "So sánh mô hình"],
    horizontal=True,
    key="prediction_subpage",
)
st.markdown('<div class="sm-section">WORKSPACE · Chọn quy trình phân tích</div>', unsafe_allow_html=True)

if mode == "Dự đoán một máy":
    st.markdown("### 01 · Dự đoán một thiết bị")

    st.write(
        "Chọn thiết bị đã đăng ký hoặc thực hiện dự đoán thử nghiệm "
        "với dữ liệu chưa gắn với thiết bị cụ thể."
    )

    # -------------------------------------------------
    # 1. CHỌN THIẾT BỊ
    # -------------------------------------------------

    available_machines = get_all_machines(
        include_inactive=False
    )

    machine_options = [None] + [
        machine["id"] for machine in available_machines
    ]

    selected_machine_id = st.selectbox(
        "Thiết bị cần dự đoán",
        options=machine_options,
        format_func=lambda machine_id: (
            "Dự đoán thử nghiệm (không gắn thiết bị)"
            if machine_id is None
            else next(
                (
                    f'{m["machine_code"]} - {m["machine_name"]}'
                    for m in available_machines
                    if m["id"] == machine_id
                ),
                str(machine_id)
            )
        ),
        key="prediction_machine_selector"
    )

    selected_machine = (
        get_machine_by_id(selected_machine_id)
        if selected_machine_id is not None
        else None
    )

    if selected_machine:
        machine_type = selected_machine["machine_type"]

        st.info(
            f"Thiết bị: **{selected_machine['machine_name']}** | "
            f"Mã: **{selected_machine['machine_code']}** | "
            f"Loại máy: **{machine_type}**"
        )
    else:
        machine_type = None
        st.info(
            "Kết quả dự đoán sẽ không được gắn với hồ sơ thiết bị."
        )

    st.divider()

    # -------------------------------------------------
    # 2. NHẬP THÔNG SỐ VẬN HÀNH
    # -------------------------------------------------

    st.subheader("Thông số vận hành")

    with st.form("single_prediction_form"):

        col1, col2 = st.columns(2)

        with col1:

            if selected_machine is None:
                input_machine_type = st.selectbox(
                    "Loại máy",
                    ["L", "M", "H"],
                    help="L: Low, M: Medium, H: High"
                )
            else:
                input_machine_type = machine_type

                st.markdown(
                    f"""
                    <div style="margin-bottom: 8px;">
                        <label style="font-size: 14px; color: #c4d0dd;">
                            Loại máy
                        </label>
                        <div style="
                            background: #0d1826;
                            border: 1px solid #3a5068;
                            border-radius: 6px;
                            padding: 9px 12px;
                            color: #edf3fa;
                            min-height: 39px;
                        ">
                            {machine_type}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            air_temp = st.number_input(
                "Nhiệt độ không khí (K)",
                min_value=250.0,
                max_value=350.0,
                value=300.0,
                step=0.1
            )

            process_temp = st.number_input(
                "Nhiệt độ quy trình (K)",
                min_value=250.0,
                max_value=400.0,
                value=310.0,
                step=0.1
            )

        with col2:

            rotational_speed = st.number_input(
                "Tốc độ quay (rpm)",
                min_value=100.0,
                max_value=5000.0,
                value=1500.0,
                step=10.0
            )

            torque = st.number_input(
                "Mô-men xoắn (Nm)",
                min_value=0.0,
                max_value=100.0,
                value=40.0,
                step=0.1
            )

            tool_wear = st.number_input(
                "Độ mài mòn dụng cụ (phút)",
                min_value=0.0,
                max_value=300.0,
                value=100.0,
                step=1.0
            )

        submitted = st.form_submit_button(
            "Dự đoán tình trạng máy",
            width="stretch"
        )

    # -------------------------------------------------
    # 3. DỰ ĐOÁN VÀ LƯU DATABASE
    # -------------------------------------------------

    if submitted:

        input_data = pd.DataFrame([{
            "Type": input_machine_type,
            "Air temperature [K]": air_temp,
            "Process temperature [K]": process_temp,
            "Rotational speed [rpm]": rotational_speed,
            "Torque [Nm]": torque,
            "Tool wear [min]": tool_wear
        }])

        try:
            predictions, probabilities = run_prediction(
                model,
                input_data,
                PREDICTION_THRESHOLD
            )

            prediction = int(predictions[0])
            probability = float(probabilities[0])

            # Lưu dữ liệu dự đoán vào SQLite
            prediction_id = save_prediction(
                machine_id=selected_machine_id,
                input_data=input_data.iloc[0].to_dict(),
                probability=probability,
                prediction=prediction,
                threshold=PREDICTION_THRESHOLD,
                source="manual",
                model_name="XGBoost"
            )

            st.session_state["last_prediction_id"] = prediction_id

            st.divider()

            show_prediction_result(
                prediction,
                probability
            )

            st.success(
                f"Đã lưu kết quả dự đoán vào lịch sử "
                f"(ID: {prediction_id})."
            )

            show_local_explanation(input_data)

        except Exception as error:
            st.error(
                f"Không thể thực hiện hoặc lưu dự đoán: {error}"
            )

    # -------------------------------------------------
    # 4. LỊCH SỬ DỰ ĐOÁN
    # -------------------------------------------------

    st.divider()
    st.subheader("Lịch sử dự đoán")

    history = get_prediction_history(
        machine_id=selected_machine_id,
        limit=20
    )

    if history:

        history_data = []

        for record in history:
            history_data.append({
                "Thời gian": record["created_at"],
                "Mã thiết bị": (
                    record["machine_code"] or "Không gắn thiết bị"
                ),
                "Xác suất hỏng (%)": round(
                    record["failure_probability"] * 100,
                    2
                ),
                "Kết quả": (
                    "Có nguy cơ hỏng"
                    if record["predicted_failure"] == 1
                    else "Bình thường"
                ),
                "Threshold": record["threshold"],
                "Nguồn": record["source"]
            })

        st.dataframe(
            pd.DataFrame(history_data),
            width="stretch",
            hide_index=True
        )

        st.caption(
            f"Hiển thị tối đa 20 lần dự đoán gần nhất."
        )

    else:
        st.info(
            "Chưa có lịch sử dự đoán cho thiết bị này."
        )

elif mode == "Dự đoán hàng loạt":
    st.markdown("### 02 · Phân tích dữ liệu hàng loạt")

    st.write(
        "Tải lên tệp CSV chứa thông số vận hành "
        "của nhiều máy để dự đoán cùng lúc."
    )

    st.info(
        "Tệp CSV cần có đủ 6 cột: Type, Air temperature [K], "
        "Process temperature [K], Rotational speed [rpm], "
        "Torque [Nm], Tool wear [min]."
    )

    template = pd.DataFrame(columns=FEATURES)

    st.download_button(
        "⬇️ Tải file CSV mẫu",
        data=template.to_csv(index=False).encode("utf-8-sig"),
        file_name="machine_input_template.csv",
        mime="text/csv"
    )

    uploaded_file = st.file_uploader(
        "Chọn tệp CSV",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            input_df = pd.read_csv(uploaded_file)

            is_valid, validated_data = validate_input_data(
                input_df
            )

            if not is_valid:
                st.error(validated_data)

            else:
                predictions, probabilities = run_prediction(
                    model,
                    validated_data,
                    PREDICTION_THRESHOLD
                )

                # Lưu từng dòng dự đoán hàng loạt vào SQLite đúng một lần
                # cho mỗi tệp/threshold trong phiên làm việc hiện tại.
                # Fingerprint ngăn Streamlit rerun tạo bản ghi trùng.
                uploaded_bytes = uploaded_file.getvalue()
                batch_fingerprint = hashlib.sha256(
                    uploaded_bytes
                    + f"|{PREDICTION_THRESHOLD:.8f}".encode("utf-8")
                ).hexdigest()

                saved_batches = st.session_state.setdefault(
                    "saved_batch_fingerprints", set()
                )
                batch_saved_count = 0
                batch_save_error = None

                if batch_fingerprint not in saved_batches:
                    try:
                        batch_records = []
                        for row_index in range(len(validated_data)):
                            row_data = validated_data.iloc[row_index]
                            batch_records.append((
                                None,
                                "csv",
                                float(row_data["Air temperature [K]"]),
                                float(row_data["Process temperature [K]"]),
                                float(row_data["Rotational speed [rpm]"]),
                                float(row_data["Torque [Nm]"]),
                                float(row_data["Tool wear [min]"]),
                                float(probabilities[row_index]),
                                int(predictions[row_index]),
                                float(PREDICTION_THRESHOLD),
                                "XGBoost"
                            ))

                        # Một transaction duy nhất: lưu toàn bộ hoặc rollback toàn bộ.
                        with get_connection() as connection:
                            connection.executemany(
                                """
                                INSERT INTO prediction_history (
                                    machine_id,
                                    source,
                                    air_temperature,
                                    process_temperature,
                                    rotational_speed,
                                    torque,
                                    tool_wear,
                                    failure_probability,
                                    predicted_failure,
                                    threshold,
                                    model_name
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """,
                                batch_records
                            )

                        batch_saved_count = len(batch_records)
                        saved_batches.add(batch_fingerprint)
                        st.session_state["saved_batch_fingerprints"] = saved_batches
                    except Exception as save_error:
                        batch_save_error = save_error
                else:
                    batch_saved_count = len(validated_data)

                result_df = input_df.copy()

                result_df["Predicted Failure"] = predictions
                result_df["Failure Probability (%)"] = (
                    probabilities * 100
                ).round(2)

                result_df["Trạng thái"] = [
                    "Có nguy cơ hỏng" if value == 1 else "Bình thường"
                    for value in predictions
                ]
                result_df["Ngưỡng phân loại"] = PREDICTION_THRESHOLD

                total = len(result_df)
                failure_count = int((predictions == 1).sum())
                normal_count = total - failure_count

                st.success(
                    f"Đã dự đoán thành công {total} bản ghi."
                )

                if batch_save_error is None:
                    st.success(
                        f"Đã lưu {batch_saved_count} kết quả vào lịch sử SQLite "
                        "với nguồn 'batch'."
                    )
                else:
                    st.error(
                        f"Không thể lưu batch vào SQLite: {batch_save_error}. "
                        "Transaction đã được rollback nên không lưu dở dang."
                    )

                col1, col2, col3 = st.columns(3)

                col1.metric("Tổng số máy", total)
                col2.metric("Bình thường", normal_count)
                col3.metric("Có nguy cơ hỏng", failure_count)

                st.subheader("Kết quả dự đoán")

                st.dataframe(
                    result_df,
                    width="stretch",
                    hide_index=True
                )

                csv_data = result_df.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    "⬇️ Tải kết quả dự đoán",
                    data=csv_data,
                    file_name="machine_predictions.csv",
                    mime="text/csv",
                    width="stretch"
                )

        except Exception as error:
            st.error(
                f"Không thể đọc hoặc xử lý tệp CSV: {error}"
            )

else:  # So sánh mô hình
    st.markdown("### 03 · Đánh giá và so sánh mô hình")
    st.write(
        "So sánh 7 thuật toán bằng Stratified 5-Fold Cross-Validation "
        "trên tập huấn luyện. Các giá trị là trung bình qua 5 fold, "
        "không phải kết quả trên tập kiểm thử."
    )

    display_comparison = cv_comparison.copy()
    display_comparison["Model"] = (
        display_comparison["Model"].map(MODEL_LABELS)
        .fillna(display_comparison["Model"])
    )

    st.subheader("Kết quả Cross-Validation")
    st.dataframe(
        display_comparison.style.format({
            "CV F1 mean": "{:.4f}", "CV F1 std": "{:.4f}",
            "CV PRECISION mean": "{:.4f}", "CV PRECISION std": "{:.4f}",
            "CV RECALL mean": "{:.4f}", "CV RECALL std": "{:.4f}",
            "CV PR_AUC mean": "{:.4f}", "CV PR_AUC std": "{:.4f}",
            "CV ROC_AUC mean": "{:.4f}", "CV ROC_AUC std": "{:.4f}",
        }),
        width="stretch", hide_index=True
    )
    st.caption(
        "F1 là tiêu chí chính để chọn mô hình; PR-AUC bổ sung thông tin "
        "về khả năng xếp hạng lớp thiểu số trong bài toán mất cân bằng."
    )

    st.divider()
    st.subheader("Biểu đồ so sánh Cross-Validation")
    metric_columns = {
        "F1-score": "CV F1 mean",
        "Precision": "CV PRECISION mean",
        "Recall": "CV RECALL mean",
        "PR-AUC": "CV PR_AUC mean",
        "ROC-AUC": "CV ROC_AUC mean",
    }
    selected_label = st.selectbox("Chọn chỉ số đánh giá", list(metric_columns))
    selected_column = metric_columns[selected_label]
    chart_data = cv_comparison.sort_values(selected_column, ascending=True)
    chart_labels = [MODEL_LABELS.get(n, n) for n in chart_data["Model"]]

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#111d2d")
    ax.set_facecolor("#111d2d")
    ax.tick_params(colors="#c4d0dd")
    ax.xaxis.label.set_color("#c4d0dd")
    ax.title.set_color("#edf3fa")
    for spine in ax.spines.values(): spine.set_color("#52657a")
    bars = ax.barh(chart_labels, chart_data[selected_column])
    ax.set_xlabel(f"CV {selected_label} (mean)")
    ax.set_xlim(0, 1)
    ax.set_title(f"So sánh mô hình theo CV {selected_label}")
    for bar in bars:
        value = bar.get_width()
        ax.text(value + 0.01, bar.get_y() + bar.get_height() / 2,
                f"{value:.3f}", va="center")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    best_row = cv_comparison.sort_values(
        ["CV F1 mean", "CV PR_AUC mean"], ascending=False
    ).iloc[0]
    st.success(
        f"Mô hình được chọn: {best_row['Model']} "
        f"(CV F1 = {best_row['CV F1 mean']:.4f}; "
        f"CV PR-AUC = {best_row['CV PR_AUC mean']:.4f})."
    )
    st.caption(
        "XGBoost được chọn vì có CV F1 trung bình cao nhất. "
        "Gradient Boosting có PR-AUC trung bình nhỉnh hơn một chút."
    )

    st.divider()
    st.subheader("Đánh giá XGBoost trên tập kiểm thử")
    st.caption(
        "Tính lại bằng phép chia stratified 80/20 (random_state=42), "
        "threshold = 0.38. Tập kiểm thử này đã được xem trong các thí nghiệm "
        "trước, không nên mô tả là holdout hoàn toàn mới."
    )
    metric_cols = st.columns(6)
    for col, (name, value) in zip(metric_cols, test_metrics.items()):
        col.metric(name, f"{value:.4f}")

    st.divider()
    st.subheader("Mức độ quan trọng của đặc trưng")
    st.caption(
        "Feature Importance của XGBoost thể hiện mức đóng góp tương đối "
        "của đặc trưng trong mô hình, không chứng minh quan hệ nhân quả."
    )
    try:
        feature_names = model.named_steps["preprocessor"].get_feature_names_out()
        importances = model.named_steps["classifier"].feature_importances_
        importance_df = pd.DataFrame({
            "Đặc trưng": feature_names,
            "Mức độ quan trọng": importances,
        }).sort_values("Mức độ quan trọng", ascending=True)
        label_map = {
            "num__Air temperature [K]": "Nhiệt độ không khí",
            "num__Process temperature [K]": "Nhiệt độ quy trình",
            "num__Rotational speed [rpm]": "Tốc độ quay",
            "num__Torque [Nm]": "Mô-men xoắn",
            "num__Tool wear [min]": "Độ mài mòn dụng cụ",
            "cat__Type_H": "Loại máy H",
            "cat__Type_L": "Loại máy L",
            "cat__Type_M": "Loại máy M",
        }
        importance_df["Đặc trưng"] = (
            importance_df["Đặc trưng"].map(label_map)
            .fillna(importance_df["Đặc trưng"])
        )
        fig, ax = plt.subplots(figsize=(9, 5))
        fig.patch.set_facecolor("#111d2d")
        ax.set_facecolor("#111d2d")
        ax.tick_params(colors="#c4d0dd")
        ax.xaxis.label.set_color("#c4d0dd")
        ax.title.set_color("#edf3fa")
        for spine in ax.spines.values(): spine.set_color("#52657a")
        ax.barh(importance_df["Đặc trưng"], importance_df["Mức độ quan trọng"])
        ax.set_xlabel("Feature Importance")
        ax.set_title("Tầm quan trọng của các đặc trưng - XGBoost")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    except Exception as error:
        st.warning(f"Không thể hiển thị Feature Importance: {error}")

    st.divider()
    st.subheader("Ma trận nhầm lẫn - XGBoost")
    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor("#111d2d")
    ax.set_facecolor("#111d2d")
    ax.tick_params(colors="#c4d0dd")
    ax.xaxis.label.set_color("#c4d0dd")
    ax.yaxis.label.set_color("#c4d0dd")
    ax.title.set_color("#edf3fa")
    sns.heatmap(
        xgb_confusion_matrix, annot=True, fmt="d",
        cmap="YlOrBr", linewidths=0.5, ax=ax
    )
    ax.set_title("Confusion Matrix - XGBoost (Test, threshold = 0.38)")
    ax.set_xlabel("Nhãn dự đoán")
    ax.set_ylabel("Nhãn thực tế")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.divider()
    st.subheader("Đánh giá tác động của điều chỉnh ngưỡng")
    st.caption(
        "Bảng dùng xác suất Out-of-Fold trên tập huấn luyện (TRAIN). "
        "Đây không phải bảng đánh giá trên tập kiểm thử."
    )
    display_thresholds = threshold_results.rename(columns={
        "threshold": "Threshold",
        "precision": "Precision",
        "recall": "Recall",
        "f1": "F1",
    })
    st.dataframe(
        display_thresholds.style.format({
            "Threshold": "{:.2f}", "Precision": "{:.4f}",
            "Recall": "{:.4f}", "F1": "{:.4f}",
        }),
        width="stretch", hide_index=True
    )
    st.info(
        f"Ứng dụng đang sử dụng threshold = {PREDICTION_THRESHOLD:.2f}. "
        "Ngưỡng được chọn từ TRAIN OOF theo F1; giảm ngưỡng thường ưu tiên "
        "Recall nhưng có thể làm tăng cảnh báo nhầm."
    )

st.markdown(r"""
<style>
/* FINAL OVERRIDE: Streamlit/BaseWeb alerts and radio pills. */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] > div > div,
[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [role="alert"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
  background-color:#17283d !important;
  background-image:none !important;
  color:#f2f6fb !important;
  border-color:#405873 !important;
  opacity:1 !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] li,
[data-testid="stAlert"] a,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
  color:#f2f6fb !important;
  -webkit-text-fill-color:#f2f6fb !important;
  opacity:1 !important;
  text-shadow:none !important;
}
[data-testid="stAlert"] svg,
[data-testid="stAlert"] svg *,
[data-testid="stAlert"] path {
  color:#ffc15c !important;
  fill:#ffc15c !important;
  stroke:#ffc15c !important;
}

/* Radio pills: undo Streamlit's dimmed label opacity. */
[data-testid="stRadio"] [role="radiogroup"] { gap:9px !important; }
[data-testid="stRadio"] [role="radiogroup"] label {
  background:#162438 !important;
  border:1px solid #405873 !important;
  border-radius:9px !important;
  padding:8px 12px !important;
  opacity:1 !important;
}
[data-testid="stRadio"] [role="radiogroup"] label *,
[data-testid="stRadio"] [role="radiogroup"] label p,
[data-testid="stRadio"] [role="radiogroup"] label span,
[data-testid="stRadio"] [role="radiogroup"] label div {
  color:#e8eef6 !important;
  -webkit-text-fill-color:#e8eef6 !important;
  opacity:1 !important;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
  background:#f4a62a !important;
  border-color:#f4a62a !important;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) *,
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p,
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) span {
  color:#101b2a !important;
  -webkit-text-fill-color:#101b2a !important;
  opacity:1 !important;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:disabled) {
  opacity:1 !important;
  background:#202f43 !important;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:disabled) * {
  color:#c5d1df !important;
  -webkit-text-fill-color:#c5d1df !important;
  opacity:1 !important;
}
div[data-testid="stAlert"][kind],
div[data-testid="stAlert"] [data-baseweb="notification"] {
  box-shadow:none !important;
  border-radius:11px !important;
}
</style>
""", unsafe_allow_html=True)
