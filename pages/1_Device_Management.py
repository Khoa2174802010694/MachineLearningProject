"""Quản lý thiết bị — Asset Management Workspace."""
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Quản lý thiết bị | Smart Maintenance Planning",
    page_icon="⚙️",
    layout="wide",
)

from src.app_shared import *
from src.navigation import render_navigation

apply_shared_theme()
render_navigation("Quản lý thiết bị", related=None)

# Page-specific visual layer, aligned with the Industrial Command Center identity.
st.markdown("""
<style>
:root {
  --bg:#0b1220; --panel:#111d2d; --panel2:#162438;
  --line:#26364a; --ink:#edf3fa; --muted:#a8b9cc;
  --amber:#f4a62a; --red:#ff6570; --green:#39c994; --blue:#68a9ff;
}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"] {
  background:#0b1220!important; color:var(--ink)!important;
}
.block-container {max-width:1600px;padding:1.25rem 2.2rem 3rem;}
[data-testid="stSidebar"] {background:#0d1827;border-right:1px solid #26364a;}
[data-testid="stSidebar"] * {color:#dce6f2!important;}
[data-testid="stMarkdownContainer"] p {color:var(--muted);}
.asset-hero {
  position:relative; overflow:hidden;
  background:linear-gradient(118deg,#14253a 0%,#172d43 55%,#253c50 100%);
  border:1px solid #31465d;border-radius:22px;padding:30px 32px;
  margin:0 0 18px;box-shadow:0 18px 50px #0005;color:#fff;
}
.asset-hero:before {
  content:"";position:absolute;right:-85px;top:-170px;width:410px;height:410px;
  border:1px solid #f4a62a33;border-radius:50%;
  box-shadow:0 0 0 32px #f4a62a09,0 0 0 70px #f4a62a08,0 0 0 112px #f4a62a05;
}
.asset-hero:after {
  content:"";position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(90deg,transparent 49.8%,#ffffff08 50%,transparent 50.2%),
  linear-gradient(0deg,transparent 49.8%,#ffffff06 50%,transparent 50.2%);
  background-size:54px 54px;opacity:.28;
}
.asset-kicker {color:#ffbd55;font-size:10px;font-weight:900;letter-spacing:2.2px;text-transform:uppercase;position:relative;z-index:1;}
.asset-title {color:#fff!important;font-size:clamp(27px,3vw,42px);font-weight:850;letter-spacing:-1.3px;margin:8px 0;position:relative;z-index:1;}
.asset-sub {color:#d2dce7!important;font-size:13px;line-height:1.7;max-width:700px;position:relative;z-index:1;}
.asset-section {display:flex;align-items:center;gap:10px;margin:26px 0 12px;color:#e9f0f7;font-size:13px;font-weight:850;letter-spacing:.3px;}
.asset-section:before {content:"";height:17px;width:3px;background:var(--amber);border-radius:4px;}
.asset-card {
  background:linear-gradient(145deg,#142236,#111c2b);
  border:1px solid #293b50;border-radius:16px;padding:18px 19px;
  box-shadow:0 8px 28px #0002;color:#edf3fa;
}
.asset-tag {display:inline-block;padding:5px 9px;border-radius:6px;background:#493a23;color:#ffc56a;font-size:10px;font-weight:900;letter-spacing:.4px;}
.asset-muted,.asset-card small {color:#a8b9cc;font-size:11px;}
div[data-testid="stTabs"] button {font-weight:800;color:#aebed0;}
div[data-testid="stTabs"] button[aria-selected="true"] {color:#ffbd55!important;}
div[data-testid="stForm"] {background:#111d2d;border:1px solid #293b50;border-radius:14px;padding:16px;}
[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label {color:#d2dce7!important;}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
  background:#0d1826!important;color:#edf3fa!important;border-color:#31445a!important;
}
[data-testid="stMetric"] {background:#142236;border:1px solid #293b50;border-radius:12px;padding:12px;}
[data-testid="stMetricLabel"] {color:#91a5bb!important;}
[data-testid="stMetricValue"] {color:#f4f7fb!important;}
[data-testid="stDataFrame"] {border:1px solid #293b50;border-radius:12px;overflow:hidden;}
.stButton button,.stFormSubmitButton button {border-radius:9px!important;font-weight:750!important;}
.stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"] {
  background:#f4a62a!important;color:#111d2d!important;border:1px solid #f4a62a!important;
}
.stButton button[kind="secondary"],.stFormSubmitButton button[kind="secondary"] {
  background:#162438!important;color:#dce6f2!important;border:1px solid #31445a!important;
}
hr {border-color:#293b50!important;}
[data-testid="stAlert"] {border-radius:10px;}
@media(max-width:850px) {
  .block-container {padding:1rem;}
  .asset-hero {padding:23px;}
  .asset-title {font-size:27px;}
}

/* Contrast patch: explicitly theme Streamlit's nested widget elements. */
h1,h2,h3,h4,h5,h6,
[data-testid="stHeading"] *,
[data-testid="stSubheader"] *,
.stMarkdown h1,.stMarkdown h2,.stMarkdown h3,.stMarkdown h4 {
  color:#edf3fa !important;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
  color:#91a5bb !important;
}
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stTextInput"] label,
[data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label,
[data-testid="stTextArea"] label,
[data-testid="stRadio"] label,
[data-testid="stDateInput"] label {
  color:#c4d0dd !important;
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  background:#0d1826 !important;
  color:#edf3fa !important;
  -webkit-text-fill-color:#edf3fa !important;
  border-color:#3a5068 !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
  color:#8295aa !important;
  -webkit-text-fill-color:#8295aa !important;
  opacity:1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * {
  color:#edf3fa !important;
}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"],
[data-baseweb="popover"] ul {
  background:#142236 !important;
  color:#edf3fa !important;
}
[role="option"] {background:#142236 !important;color:#edf3fa !important;}
[role="option"]:hover {background:#243a52 !important;}
[data-testid="stTabs"] [role="tab"] {color:#aebed0 !important;}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color:#ffbd55 !important;border-bottom-color:#f4a62a !important;
}
[data-testid="stRadio"] label,
[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
  color:#c4d0dd !important;
}
[data-testid="stRadio"] [role="radiogroup"] {
  gap:7px !important;
}
[data-testid="stExpander"] {
  background:#111d2d !important;border:1px solid #31445a !important;
  border-radius:12px !important;overflow:hidden;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * {
  background:#111d2d !important;color:#dce6f2 !important;
}
[data-testid="stForm"] {
  background:#111d2d !important;border:1px solid #293b50 !important;
}
[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button {
  border-radius:9px !important;font-weight:800 !important;
}
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stButton"] button[kind="primary"] {
  background:#f4a62a !important;color:#101b2a !important;
  border:1px solid #f4a62a !important;
}
[data-testid="stFormSubmitButton"] button[kind="secondary"],
[data-testid="stButton"] button[kind="secondary"] {
  background:#162438 !important;color:#e7eef6 !important;
  border:1px solid #3a5068 !important;
}
[data-testid="stAlert"] p {color:#e7eef6 !important;}
[data-testid="stDataFrame"] {background:#111d2d !important;}
/* Selected asset header and helper text */
.asset-card,.asset-card * {color:#edf3fa;}
.asset-card .asset-muted {color:#91a5bb !important;}


/* Final contrast corrections for submit buttons and warning callouts. */
[data-testid="stFormSubmitButton"] button,
[data-testid="stFormSubmitButton"] button *,
[data-testid="stButton"] button[kind="primary"],
[data-testid="stButton"] button[kind="primary"] * {
  background:#f4a62a !important;
  color:#101b2a !important;
  -webkit-text-fill-color:#101b2a !important;
  border-color:#f4a62a !important;
  opacity:1 !important;
  text-shadow:none !important;
}
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stButton"] button[kind="primary"]:hover {
  background:#ffc15c !important;
  border-color:#ffc15c !important;
  color:#101b2a !important;
}
[data-testid="stFormSubmitButton"] button:disabled,
[data-testid="stFormSubmitButton"] button:disabled *,
[data-testid="stButton"] button:disabled,
[data-testid="stButton"] button:disabled * {
  color:#263345 !important;
  -webkit-text-fill-color:#263345 !important;
  opacity:.78 !important;
}
[data-testid="stAlert"][data-testid="stAlert"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
  color:#ffe2a8 !important;
  -webkit-text-fill-color:#ffe2a8 !important;
}
[data-testid="stAlert"] {
  background:#302719 !important;
  border:1px solid #795b2b !important;
  border-radius:10px !important;
}
[data-testid="stAlert"] svg {
  fill:#ffbd55 !important;
  color:#ffbd55 !important;
}

</style>
""", unsafe_allow_html=True)

st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)

st.markdown("""<style>

/* =========================================================
   DEVICE MANAGEMENT · targeted contrast repair
   Overrides shared theme and previous page-level CSS layers.
   ========================================================= */

/* Headings and supporting copy */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] h5,
[data-testid="stAppViewContainer"] h6,
[data-testid="stHeading"] *,
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
    color: #edf3fa !important;
}
[data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * {
    color: #aebed0 !important;
}

/* Radio device selector: dark cards, readable device names */
[data-testid="stRadio"] [role="radiogroup"] {
    gap: 8px !important;
}
[data-testid="stRadio"] [role="radiogroup"] label,
[data-testid="stRadio"] label[data-baseweb="radio"],
[data-testid="stRadio"] [data-baseweb="radio"] {
    background: #142236 !important;
    border: 1px solid #3a5068 !important;
    border-radius: 10px !important;
    color: #edf3fa !important;
}
[data-testid="stRadio"] [role="radiogroup"] label *,
[data-testid="stRadio"] label[data-baseweb="radio"] *,
[data-testid="stRadio"] [data-baseweb="radio"] * {
    color: #edf3fa !important;
    -webkit-text-fill-color: #edf3fa !important;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
    background: #20364d !important;
    border-color: #f4a62a !important;
}
[data-testid="stRadio"] input {
    accent-color: #f4a62a !important;
}

/* Selectboxes and dropdowns */
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: #0d1826 !important;
    border: 1px solid #526b85 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * {
    color: #edf3fa !important;
    -webkit-text-fill-color: #edf3fa !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
    background: #142236 !important;
    color: #edf3fa !important;
}
[role="option"] * {
    color: #edf3fa !important;
}

/* Number input: including the +/- stepper controls */
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #0d1826 !important;
    color: #edf3fa !important;
    -webkit-text-fill-color: #edf3fa !important;
    border-color: #526b85 !important;
}
[data-testid="stNumberInput"] button {
    background: #20364d !important;
    color: #edf3fa !important;
    border-color: #526b85 !important;
}
[data-testid="stNumberInput"] button *,
[data-testid="stNumberInput"] button svg {
    color: #edf3fa !important;
    fill: #edf3fa !important;
    stroke: #edf3fa !important;
}

/* Warning/info/success/error messages: never pale text on pale surface */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: #302719 !important;
    border-color: #795b2b !important;
    color: #ffe2a8 !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] strong,
[data-testid="stAlert"] li {
    color: #ffe2a8 !important;
    -webkit-text-fill-color: #ffe2a8 !important;
}
[data-testid="stAlert"] svg {
    color: #ffbd55 !important;
    fill: #ffbd55 !important;
    stroke: #ffbd55 !important;
}

/* Buttons: preserve clear text contrast in every state */
[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button {
    opacity: 1 !important;
}
[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stButton"] button[kind="primary"] *,
[data-testid="stFormSubmitButton"] button[kind="primary"] * {
    background: #f4a62a !important;
    color: #101b2a !important;
    -webkit-text-fill-color: #101b2a !important;
}
[data-testid="stButton"] button[kind="secondary"],
[data-testid="stFormSubmitButton"] button[kind="secondary"],
[data-testid="stButton"] button[kind="secondary"] *,
[data-testid="stFormSubmitButton"] button[kind="secondary"] * {
    background: #20364d !important;
    color: #edf3fa !important;
    -webkit-text-fill-color: #edf3fa !important;
}

/* Tabs: distinguish inactive, active and keyboard-focused states */
[data-testid="stTabs"] [role="tab"] {
    color: #bdcad8 !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #ffc15c !important;
    border-bottom: 2px solid #f4a62a !important;
}
[data-testid="stTabs"] [role="tab"]:focus {
    outline: 2px solid #f4a62a !important;
    outline-offset: 2px !important;
}

</style>""", unsafe_allow_html=True)

st.markdown("""
<div class="asset-hero">
  <div class="asset-kicker">Smart Maintenance Planning · Asset Operations / Industrial Intelligence</div>
  <div class="asset-title">Quản lý thiết bị</div>
  <div class="asset-sub">Quản lý hồ sơ tài sản, cập nhật thông số vận hành và khởi chạy đánh giá rủi ro trên cùng một workspace.</div>
</div>
""", unsafe_allow_html=True)

machines = get_all_machines()
total = len(machines)
active = sum(m["status"] == "active" for m in machines)
maintenance = sum(m["status"] == "maintenance" for m in machines)
inactive = sum(m["status"] == "inactive" for m in machines)

k1, k2, k3, k4 = st.columns(4)
k1.metric("TỔNG THIẾT BỊ", total)
k2.metric("ĐANG HOẠT ĐỘNG", active)
k3.metric("ĐANG BẢO TRÌ", maintenance)
k4.metric("NGỪNG HOẠT ĐỘNG", inactive)

st.markdown('<div class="sm-section">ASSET WORKSPACE · Danh mục và hồ sơ thiết bị</div>', unsafe_allow_html=True)
tab_assets, tab_add = st.tabs(["◈  Danh mục & hồ sơ thiết bị", "＋  Đăng ký thiết bị"])

status_labels = {
    "active": "Đang hoạt động",
    "maintenance": "Đang bảo trì",
    "inactive": "Ngừng hoạt động",
}
type_labels = {"L": "Low (L)", "M": "Medium (M)", "H": "High (H)"}

with tab_assets:
    if not machines:
        st.info("Chưa có thiết bị. Mở tab **Đăng ký thiết bị** để tạo hồ sơ đầu tiên.")
    else:
        left, right = st.columns([0.88, 1.75], gap="large")
        with left:
            st.markdown("#### Danh mục thiết bị")
            search = st.text_input(
                "Tìm thiết bị",
                placeholder="Nhập mã, tên hoặc vị trí...",
                key="asset_search",
                label_visibility="collapsed",
            )
            filtered = [
                m for m in machines
                if search.strip().lower() in " ".join([
                    str(m["machine_code"]), str(m["machine_name"]),
                    str(m["location"] or "")
                ]).lower()
            ]
            status_filter = st.selectbox(
                "Lọc trạng thái",
                ["Tất cả", "Đang hoạt động", "Đang bảo trì", "Ngừng hoạt động"],
                key="asset_status_filter",
            )
            status_key = {
                "Đang hoạt động": "active",
                "Đang bảo trì": "maintenance",
                "Ngừng hoạt động": "inactive",
            }.get(status_filter)
            if status_key:
                filtered = [m for m in filtered if m["status"] == status_key]

            if filtered:
                options = [m["id"] for m in filtered]
                if st.session_state.get("asset_selected_id") not in options:
                    st.session_state["asset_selected_id"] = options[0]
                selected_id = st.radio(
                    "Thiết bị",
                    options=options,
                    format_func=lambda mid: next(
                        f'{m["machine_code"]}  ·  {m["machine_name"]}'
                        for m in filtered if m["id"] == mid
                    ),
                    key="asset_selected_id",
                    label_visibility="collapsed",
                )
                st.caption(f"{len(filtered)} / {total} thiết bị")
            else:
                selected_id = None
                st.warning("Không tìm thấy thiết bị phù hợp.")

        with right:
            if selected_id is not None:
                machine = get_machine_by_id(selected_id)
                if machine:
                    st.markdown(
                        f"""
                        <div class="asset-card">
                          <div class="asset-kicker">Selected asset · {machine['machine_code']}</div>
                          <div style="font-size:23px;font-weight:800;color:#edf3fa;margin:4px 0">
                            {machine['machine_name']}
                          </div>
                          <span class="asset-tag">{status_labels.get(machine['status'], machine['status'])}</span>
                          <span style="color:#91a5bb;font-size:12px;margin-left:8px">
                            {machine['location'] or 'Chưa cập nhật vị trí'}
                          </span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    profile_tab, predict_tab, history_tab = st.tabs([
                        "Thông tin thiết bị", "Thông số & dự đoán", "Lịch sử đánh giá"
                    ])

                    with profile_tab:
                        st.markdown("#### Hồ sơ tài sản")
                        with st.form(f"edit_asset_{selected_id}"):
                            a, b = st.columns(2)
                            with a:
                                edit_code = st.text_input("Mã thiết bị *", value=machine["machine_code"])
                                edit_name = st.text_input("Tên thiết bị *", value=machine["machine_name"])
                                edit_type = st.selectbox(
                                    "Loại máy",
                                    ["L", "M", "H"],
                                    index=["L", "M", "H"].index(machine["machine_type"])
                                    if machine["machine_type"] in ["L", "M", "H"] else 0,
                                    format_func=lambda x: type_labels[x],
                                )
                                edit_location = st.text_input("Khu vực / vị trí", value=machine["location"] or "")
                            with b:
                                edit_manufacturer = st.text_input("Nhà sản xuất", value=machine["manufacturer"] or "")
                                edit_model = st.text_input("Model thiết bị", value=machine["model_number"] or "")
                                edit_installation = st.text_input(
                                    "Ngày lắp đặt (YYYY-MM-DD)",
                                    value=machine["installation_date"] or "",
                                )
                                edit_status = st.selectbox(
                                    "Trạng thái",
                                    ["active", "maintenance", "inactive"],
                                    index=["active", "maintenance", "inactive"].index(machine["status"]),
                                    format_func=lambda x: status_labels[x],
                                )
                            edit_notes = st.text_area("Ghi chú", value=machine["notes"] or "", height=75)
                            save_profile = st.form_submit_button("Lưu thay đổi hồ sơ", type="primary", width="stretch")
                        if save_profile:
                            if not edit_code.strip() or not edit_name.strip():
                                st.error("Mã và tên thiết bị không được để trống.")
                            else:
                                try:
                                    update_machine(
                                        selected_id,
                                        machine_code=edit_code.strip(),
                                        machine_name=edit_name.strip(),
                                        machine_type=edit_type,
                                        location=edit_location or None,
                                        manufacturer=edit_manufacturer or None,
                                        model_number=edit_model or None,
                                        installation_date=edit_installation or None,
                                        status=edit_status,
                                        notes=edit_notes or None,
                                    )
                                    st.success("Đã cập nhật hồ sơ thiết bị.")
                                    st.rerun()
                                except Exception as error:
                                    st.error(f"Không thể cập nhật thiết bị: {error}")

                    with predict_tab:
                        st.markdown("#### Ghi nhận thông số vận hành")
                        st.caption(
                            "Nhập một bộ thông số đo tại thời điểm kiểm tra để chạy XGBoost. "
                            "Các giá trị này được lưu thành lịch sử dự đoán, không ghi đè hồ sơ thiết bị."
                        )
                        with st.form(f"asset_prediction_{selected_id}"):
                            p1, p2 = st.columns(2)
                            with p1:
                                st.text_input("Loại máy", value=machine["machine_type"], disabled=True)
                                air_temp = st.number_input("Nhiệt độ không khí (K)", 250.0, 350.0, 300.0, 0.1)
                                process_temp = st.number_input("Nhiệt độ quy trình (K)", 250.0, 400.0, 310.0, 0.1)
                            with p2:
                                rotational_speed = st.number_input("Tốc độ quay (rpm)", 100.0, 5000.0, 1500.0, 10.0)
                                torque = st.number_input("Mô-men xoắn (Nm)", 0.0, 100.0, 40.0, 0.1)
                                tool_wear = st.number_input("Độ mài mòn dụng cụ (phút)", 0.0, 300.0, 100.0, 1.0)
                            run_asset_prediction = st.form_submit_button(
                                "Phân tích tình trạng thiết bị",
                                type="primary",
                                width="stretch",
                            )
                        if run_asset_prediction:
                            input_data = pd.DataFrame([{
                                "Type": machine["machine_type"],
                                "Air temperature [K]": air_temp,
                                "Process temperature [K]": process_temp,
                                "Rotational speed [rpm]": rotational_speed,
                                "Torque [Nm]": torque,
                                "Tool wear [min]": tool_wear,
                            }])
                            try:
                                predictions, probabilities = run_prediction(
                                    model, input_data, PREDICTION_THRESHOLD
                                )
                                prediction = int(predictions[0])
                                probability = float(probabilities[0])
                                prediction_id = save_prediction(
                                    machine_id=selected_id,
                                    input_data=input_data.iloc[0].to_dict(),
                                    probability=probability,
                                    prediction=prediction,
                                    threshold=PREDICTION_THRESHOLD,
                                    source="manual",
                                    model_name="XGBoost",
                                )
                                st.session_state["asset_last_prediction_id"] = prediction_id
                                st.markdown("---")
                                show_prediction_result(prediction, probability)
                                st.success(f"Đã lưu kết quả vào lịch sử thiết bị (ID: {prediction_id}).")
                                show_local_explanation(input_data)
                            except Exception as error:
                                st.error(f"Không thể dự đoán hoặc lưu kết quả: {error}")

                    with history_tab:
                        st.markdown("#### Lịch sử dự đoán của thiết bị")
                        history = get_prediction_history(machine_id=selected_id, limit=20)
                        if history:
                            rows = []
                            for record in history:
                                rows.append({
                                    "Thời gian": record["created_at"],
                                    "Xác suất hỏng (%)": round(float(record["failure_probability"]) * 100, 2),
                                    "Kết quả": "Có nguy cơ" if int(record["predicted_failure"]) == 1 else "Bình thường",
                                    "Ngưỡng": record["threshold"],
                                    "Mô hình": record["model_name"],
                                })
                            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
                        else:
                            st.info("Thiết bị chưa có lịch sử dự đoán.")

                    st.markdown("---")
                    with st.expander("Thao tác vòng đời thiết bị", expanded=False):
                        st.warning(
                            "Ngừng theo dõi sẽ chuyển trạng thái thiết bị sang 'Ngừng hoạt động'. "
                            "Hồ sơ và lịch sử dự đoán vẫn được giữ lại."
                        )
                        if machine["status"] != "inactive":
                            if st.button("Ngừng theo dõi thiết bị", key=f"deactivate_{selected_id}"):
                                try:
                                    delete_machine(selected_id)
                                    st.success("Đã chuyển thiết bị sang trạng thái ngừng hoạt động.")
                                    st.rerun()
                                except Exception as error:
                                    st.error(f"Không thể cập nhật trạng thái: {error}")
                        else:
                            st.caption("Thiết bị này hiện đã ngừng theo dõi.")
            else:
                st.info("Chọn một thiết bị ở danh sách bên trái để xem và thao tác.")

with tab_add:
    st.markdown("#### Đăng ký tài sản mới")
    st.caption("Tạo hồ sơ trước. Sau khi lưu, có thể chọn thiết bị ở tab danh mục để nhập thông số vận hành và dự đoán.")
    with st.form("add_asset_workspace", clear_on_submit=True):
        a, b = st.columns(2)
        with a:
            new_code = st.text_input("Mã thiết bị *", placeholder="Ví dụ: CNC-002")
            new_name = st.text_input("Tên thiết bị *", placeholder="Ví dụ: Máy CNC số 2")
            new_type = st.selectbox("Loại máy *", ["L", "M", "H"], format_func=lambda x: type_labels[x])
            new_location = st.text_input("Khu vực / vị trí", placeholder="Ví dụ: Xưởng A")
        with b:
            new_manufacturer = st.text_input("Nhà sản xuất")
            new_model = st.text_input("Model thiết bị")
            new_installation = st.text_input("Ngày lắp đặt (YYYY-MM-DD)")
            new_notes = st.text_area("Ghi chú", height=95)
        create_asset = st.form_submit_button("＋  Đăng ký thiết bị", type="primary", width="stretch")
    if create_asset:
        if not new_code.strip() or not new_name.strip():
            st.error("Vui lòng nhập mã và tên thiết bị.")
        else:
            try:
                add_machine(
                    machine_code=new_code.strip(),
                    machine_name=new_name.strip(),
                    machine_type=new_type,
                    location=new_location or None,
                    manufacturer=new_manufacturer or None,
                    model_number=new_model or None,
                    installation_date=new_installation or None,
                    notes=new_notes or None,
                )
                st.success(f"Đã đăng ký thiết bị {new_code.strip()}.")
                st.rerun()
            except Exception as error:
                st.error(f"Không thể đăng ký thiết bị: {error}")

st.caption(
    "Smart Maintenance Planning · Asset records are separated from operational readings. "
    "Predictions support maintenance decisions and do not guarantee machine failure."
)
