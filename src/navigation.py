"""Branded sidebar navigation for Smart Maintenance Planning."""
from __future__ import annotations
import streamlit as st

PAGES = {
    "Dashboard": ("app.py", "⌂", "Tổng quan vận hành"),
    "Quản lý thiết bị": ("pages/1_Device_Management.py", "▦", "Danh mục tài sản"),
    "Dự đoán hỏng hóc": ("pages/2_Prediction.py", "⌁", "Machine learning"),
    "Đánh giá rủi ro": ("pages/3_Risk_Assessment.py", "◈", "Risk intelligence"),
    "Lập kế hoạch bảo trì": ("pages/4_Maintenance_Planning.py", "▤", "Maintenance planning"),
    "Giám sát & cảnh báo": ("pages/5_Monitoring.py", "⌖", "Monitoring center"),
    "Quản lý bảo trì": ("pages/6_Maintenance_Management.py", "⚒", "Work orders"),
}

SIDEBAR_CSS = """
<style>
[data-testid="stSidebarNav"] {display:none!important;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#0b1422 0%,#101e30 100%)!important;border-right:1px solid #26384d!important;}
[data-testid="stSidebar"] > div:first-child {padding-top:1.1rem;}
.sm-brand {padding:12px 10px 20px;margin:0 0 14px;border-bottom:1px solid #26384a;}
.sm-brand-mark {display:flex;align-items:center;gap:10px;margin-bottom:14px;}
.sm-brand-icon {width:38px;height:38px;display:flex;align-items:center;justify-content:center;border-radius:11px;background:linear-gradient(145deg,#ffbd55,#e88719);color:#101a28;font-size:21px;font-weight:900;box-shadow:0 5px 18px #e8871933;}
.sm-brand-kicker {font-size:9px;letter-spacing:1.8px;text-transform:uppercase;color:#f5b34c;font-weight:900;}
.sm-brand-name {font-size:17px;line-height:1.12;font-weight:900;letter-spacing:-.45px;color:#f3f6fb;margin-top:5px;}
.sm-brand-sub {font-size:10px;color:#8498ae;margin-top:5px;line-height:1.45;}
.sm-nav-label {font-size:9px;letter-spacing:1.5px;text-transform:uppercase;color:#71869e;font-weight:900;padding:8px 10px 7px;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {border:1px solid transparent!important;border-radius:9px!important;padding:9px 10px!important;margin:2px 0!important;min-height:40px!important;background:transparent!important;transition:all .15s ease;}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {background:#1a2b40!important;border-color:#30445b!important;}
[data-testid="stSidebar"] [data-testid="stPageLink"] p {color:#c5d2e1!important;font-size:12px!important;font-weight:650!important;}
.sm-active {display:flex;align-items:center;gap:10px;background:linear-gradient(90deg,#49351c,#2b2b2b)!important;border:1px solid #765326;border-radius:9px;padding:10px;margin:3px 0;color:#ffd18a;font-size:12px;font-weight:800;}
.sm-active-dot {width:6px;height:6px;border-radius:50%;background:#ffb340;box-shadow:0 0 10px #ffb340;}
.sm-sidebar-foot {margin:24px 8px 8px;padding:12px 10px;border-top:1px solid #26384a;color:#71869e;font-size:9px;line-height:1.6;}
.sm-sidebar-foot b {color:#aebed0;font-weight:700;}
</style>
"""

def render_navigation(active: str, related: list[str] | None = None) -> None:
    """Render branded product identity and consistent navigation in the sidebar."""
    st.markdown(SIDEBAR_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("""
        <div class="sm-brand">
          <div class="sm-brand-mark">
            <div class="sm-brand-icon">⌁</div>
            <div><div class="sm-brand-kicker">Industrial intelligence</div>
              <div class="sm-brand-name">SMART MAINTENANCE<br>PLANNING</div></div>
          </div>
          <div class="sm-brand-sub">Risk-based maintenance decision support<br>Machine Learning · Asset Operations</div>
        </div>
        <div class="sm-nav-label">WORKSPACE</div>
        """, unsafe_allow_html=True)
        for name, (path, icon, description) in PAGES.items():
            if name == active:
                st.markdown(
                    f'<div class="sm-active"><span class="sm-active-dot"></span><span>{icon}</span><span>{name}</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.page_link(path, label=name, icon=None, help=description, width="stretch")
        st.markdown("""
        <div class="sm-sidebar-foot"><b>SMART MAINTENANCE PLANNING</b><br>Predict · Assess · Plan · Maintain<br><span>Decision support powered by Machine Learning</span></div>
        """, unsafe_allow_html=True)
