"""Executive operations dashboard — Smart Maintenance Planning."""
import streamlit as st
st.set_page_config(page_title="Smart Maintenance Planning | Dashboard", page_icon="⚙️", layout="wide")

from src.app_shared import *
from src.navigation import render_navigation

apply_shared_theme()

# Dashboard visual system v2 — editorial industrial command center.
st.markdown("""
<style>
:root{--bg:#0b1220;--panel:#111d2d;--panel2:#162438;--line:#26364a;--ink:#edf3fa;--muted:#93a4b8;--amber:#f4a62a;--red:#ff6570;--green:#39c994;--blue:#68a9ff}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#0b1220!important;color:var(--ink)!important}
.block-container{max-width:1600px;padding:1.25rem 2.2rem 3rem}
[data-testid="stSidebar"]{background:#0d1827;border-right:1px solid #26364a}
[data-testid="stSidebar"] *{color:#dce6f2!important}
[data-testid="stMarkdownContainer"] p{color:var(--muted)}
.sm-topline{display:flex;justify-content:space-between;align-items:center;gap:12px;color:#8194aa;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;margin:4px 0 18px}
.sm-live{display:inline-flex;align-items:center;gap:8px;color:#8fe0bf;background:#102b29;border:1px solid #23534b;border-radius:99px;padding:6px 11px;font-size:10px;letter-spacing:.7px}
.sm-dot{width:7px;height:7px;border-radius:50%;background:#39c994;box-shadow:0 0 12px #39c994}
.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 55%,#253c50 100%);border:1px solid #31465d;border-radius:22px;padding:30px 32px;margin:0 0 18px;box-shadow:0 18px 50px #0005}
.sm-hero:before{content:"";position:absolute;right:-85px;top:-170px;width:410px;height:410px;border:1px solid #f4a62a33;border-radius:50%;box-shadow:0 0 0 32px #f4a62a09,0 0 0 70px #f4a62a08,0 0 0 112px #f4a62a05}
.sm-hero:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 49.8%,#ffffff08 50%,transparent 50.2%),linear-gradient(0deg,transparent 49.8%,#ffffff06 50%,transparent 50.2%);background-size:54px 54px;opacity:.28;pointer-events:none}
.sm-eyebrow{font-size:10px;font-weight:900;letter-spacing:2.2px;color:#ffbd55;text-transform:uppercase;margin-bottom:12px;position:relative;z-index:1}
.sm-hero h1{font-size:clamp(27px,3vw,42px);font-weight:850;letter-spacing:-1.3px;color:#fff!important;line-height:1.08;margin:0 0 11px!important;padding:0!important;border:0!important;position:relative;z-index:1}
.sm-hero p{font-size:13px;line-height:1.7;color:#b9c8d8!important;max-width:660px;margin:0;position:relative;z-index:1}
.sm-hero-meta{display:flex;gap:9px;flex-wrap:wrap;margin-top:22px;position:relative;z-index:1}
.sm-chip{font-size:10px;color:#d9e4ef;background:#ffffff0d;border:1px solid #ffffff1b;padding:7px 11px;border-radius:7px}
.sm-section{display:flex;align-items:center;gap:10px;margin:26px 0 12px;color:#e9f0f7;font-size:13px;font-weight:850;letter-spacing:.3px}
.sm-section:before{content:"";height:17px;width:3px;background:var(--amber);border-radius:4px}
.sm-kpi{position:relative;background:linear-gradient(145deg,#142236,#101b2a);border:1px solid #293b50;border-radius:15px;padding:16px 17px 15px;min-height:116px;overflow:hidden}
.sm-kpi:after{content:"";position:absolute;width:100px;height:100px;border-radius:50%;right:-46px;top:-55px;background:var(--glow,#f4a62a);opacity:.12}
.sm-kpi-label{font-size:9px;letter-spacing:1.3px;text-transform:uppercase;color:#91a5bb;font-weight:800}
.sm-kpi-value{font-size:34px;line-height:1.15;color:#f6f8fb;font-weight:850;letter-spacing:-1.4px;margin-top:9px}
.sm-kpi-note{font-size:10px;color:#8194a9;margin-top:5px}
.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #293b50;border-radius:16px;padding:18px 19px;height:100%;box-shadow:0 8px 28px #0002}
.sm-panel-title{font-size:13px;font-weight:850;color:#eaf1f8;margin-bottom:4px}
.sm-panel-sub{font-size:10px;color:#8194a9;margin-bottom:14px}
.sm-empty{padding:20px 14px;text-align:center;color:#8799ad;font-size:11px;background:#0d1826;border:1px dashed #31445a;border-radius:11px}
.sm-alert{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 12px;border:1px solid #4b3940;background:#251e29;border-radius:10px;margin:8px 0}
.sm-alert-name{font-size:11px;font-weight:800;color:#edf3fa}.sm-alert-meta{font-size:10px;color:#91a2b5;margin-top:4px}
.sm-pill{font-size:9px;font-weight:900;letter-spacing:.5px;padding:6px 8px;border-radius:6px;white-space:nowrap;background:#493a23;color:#ffc56a}.sm-pill.red{background:#48252d;color:#ff8790}.sm-pill.green{background:#173b34;color:#6fe0b2}
.sm-statline{display:flex;justify-content:space-between;gap:10px;padding:10px 0;border-bottom:1px solid #26364a;font-size:11px;color:#93a4b8}.sm-statline strong{color:#e9f1f8}
.sm-minihead{font-size:9px;color:#8094aa;text-transform:uppercase;letter-spacing:1.1px;font-weight:800;margin:12px 0 7px}
[data-testid="stDataFrame"]{border:1px solid #293b50;border-radius:12px;overflow:hidden}
[data-testid="stMetric"]{background:#142236;border:1px solid #293b50;border-radius:12px;padding:12px}
[data-testid="stMetricLabel"]{color:#91a5bb!important}
[data-testid="stMetricValue"]{color:#f4f7fb!important}
.stProgress>div>div>div>div{background:#f4a62a!important}
.stButton button,.stPageLink button{border-radius:9px!important}
hr{border-color:#293b50!important}
@media(max-width:850px){.block-container{padding:1rem}.sm-hero{padding:23px}.sm-hero h1{font-size:27px}}
</style>
""", unsafe_allow_html=True)

render_navigation("Dashboard", related=[])

dashboard_machines = [dict(row) for row in get_all_machines()]
dashboard_predictions = get_prediction_history(limit=2000)
dashboard_maintenance = [dict(row) for row in get_maintenance_records(limit=1000)]
machine_df = pd.DataFrame([dict(m) for m in dashboard_machines]) if dashboard_machines else pd.DataFrame()
prediction_df = pd.DataFrame([dict(r) for r in dashboard_predictions]) if dashboard_predictions else pd.DataFrame()
if not prediction_df.empty:
    prediction_df["created_dt"] = pd.to_datetime(prediction_df["created_at"], errors="coerce")
    prediction_df["failure_probability"] = pd.to_numeric(prediction_df["failure_probability"], errors="coerce").fillna(0)
    prediction_df["predicted_failure"] = pd.to_numeric(prediction_df["predicted_failure"], errors="coerce").fillna(0)
    registered_predictions = prediction_df[prediction_df["machine_id"].notna()].copy()
    latest_dashboard = registered_predictions.sort_values(["created_dt", "id"], ascending=[False, False]).drop_duplicates("machine_id", keep="first")
else:
    latest_dashboard = pd.DataFrame()
count_status = lambda key: sum(str(m.get("status", "")).lower() == key for m in dashboard_machines)
total_machines = len(dashboard_machines)
active_machines = count_status("active")
in_maintenance_machines = count_status("maintenance")
inactive_machines = count_status("inactive")
monitored_machines = len(latest_dashboard)
risky_machines = int((latest_dashboard["predicted_failure"] == 1).sum()) if monitored_machines else 0
pending_jobs = sum(str(r.get("status", "")).lower() == "pending" for r in dashboard_maintenance)
active_jobs = sum(str(r.get("status", "")).lower() == "in_progress" for r in dashboard_maintenance)
completed_jobs = sum(str(r.get("status", "")).lower() == "completed" for r in dashboard_maintenance)
total_jobs = len(dashboard_maintenance)

# Command header and editorial hero
st.markdown(f"""<div class="sm-topline"><span>SMART MAINTENANCE PLANNING&nbsp; / &nbsp;COMMAND CENTER</span><span class="sm-live"><i class="sm-dot"></i> SYSTEM READY</span></div>
<div class="sm-hero"><div class="sm-eyebrow">SMART MAINTENANCE PLANNING &nbsp; / &nbsp; INDUSTRIAL INTELLIGENCE</div><h1>Trung tâm điều hành<br>bảo trì thông minh.</h1><p>Nền tảng hỗ trợ ra quyết định bảo trì dựa trên Machine Learning. Kết nối dữ liệu thiết bị, dự đoán nguy cơ, đánh giá rủi ro và kế hoạch hành động trong một không gian vận hành thống nhất.</p><div class="sm-hero-meta"><span class="sm-chip">◈ {total_machines} tài sản đã đăng ký</span><span class="sm-chip">◎ {monitored_machines} tài sản có dự đoán</span><span class="sm-chip">✦ XGBoost · Risk-based planning</span></div></div>""", unsafe_allow_html=True)

# KPI strip
st.markdown('<div class="sm-section">Bức tranh vận hành</div>', unsafe_allow_html=True)
kpis = [
    ("ASSETS IN SYSTEM", total_machines, "Tổng hồ sơ thiết bị", "#f4a62a"),
    ("OPERATIONAL", active_machines, f"{active_machines/total_machines*100:.0f}% tổng tài sản" if total_machines else "Chưa có dữ liệu", "#39c994"),
    ("RISK FLAGGED", risky_machines, "Theo dự đoán mới nhất / máy", "#ff6570"),
    ("IN MAINTENANCE", in_maintenance_machines, "Đang trong trạng thái bảo trì", "#68a9ff"),
]
cols=st.columns(4,gap="medium")
for col,(label,value,note,glow) in zip(cols,kpis):
    with col: st.markdown(f'<div class="sm-kpi" style="--glow:{glow}"><div class="sm-kpi-label">{label}</div><div class="sm-kpi-value">{value:,}</div><div class="sm-kpi-note">{note}</div></div>',unsafe_allow_html=True)

# Two-column command view: priority list + fleet pulse
st.markdown('<div class="sm-section">Tín hiệu cần chú ý</div>',unsafe_allow_html=True)
main_left,main_right=st.columns([1.25,.75],gap="large")
with main_left:
    st.markdown('<div class="sm-panel"><div class="sm-panel-title">Risk watchlist</div><div class="sm-panel-sub">Thiết bị có dự đoán mới nhất được phân loại là có nguy cơ · sắp xếp theo xác suất giảm dần</div>',unsafe_allow_html=True)
    risk_table=latest_dashboard[latest_dashboard["predicted_failure"]==1].copy() if not latest_dashboard.empty else pd.DataFrame()
    if not risk_table.empty:
        risk_table=risk_table.sort_values("failure_probability",ascending=False).head(6)
        for _,row in risk_table.iterrows():
            prob=float(row.get("failure_probability",0))*100
            name=row.get("machine_name") or row.get("machine_code") or "Thiết bị"
            code=row.get("machine_code") or "Chưa có mã"
            severity="red" if prob>=70 else ""
            st.markdown(f'<div class="sm-alert"><div><div class="sm-alert-name">{name}</div><div class="sm-alert-meta">{code} &nbsp;·&nbsp; Xác suất dự đoán {prob:.1f}%</div></div><span class="sm-pill {severity}">REVIEW</span></div>',unsafe_allow_html=True)
    elif total_machines and monitored_machines:
        st.markdown('<div class="sm-empty">Không có thiết bị nào được phân loại nguy cơ trong lần dự đoán mới nhất.</div>',unsafe_allow_html=True)
    else:
        st.markdown('<div class="sm-empty">Chưa có dữ liệu dự đoán gắn với thiết bị.<br>Chạy dự đoán cho một thiết bị để tạo danh sách ưu tiên.</div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)
with main_right:
    st.markdown('<div class="sm-panel"><div class="sm-panel-title">Fleet pulse</div><div class="sm-panel-sub">Phân bổ trạng thái tài sản trong hệ thống</div>',unsafe_allow_html=True)
    if total_machines:
        status_rows=[("Đang hoạt động",active_machines,"#39c994"),("Đang bảo trì",in_maintenance_machines,"#f4a62a"),("Ngừng hoạt động",inactive_machines,"#71849a")]
        for label,val,color in status_rows:
            pct=val/total_machines*100
            st.markdown(f'<div class="sm-statline"><span>{label}</span><strong>{val} &nbsp; <span style="color:#8da0b5;font-weight:500">{pct:.0f}%</span></strong></div><div style="height:6px;background:#25364a;border-radius:9px;margin:0 0 12px;overflow:hidden"><div style="width:{pct:.1f}%;height:100%;background:{color};border-radius:9px"></div></div>',unsafe_allow_html=True)
    else: st.markdown('<div class="sm-empty">Chưa có tài sản để thống kê.</div>',unsafe_allow_html=True)
    st.markdown('<div class="sm-minihead">Prediction coverage</div>',unsafe_allow_html=True)
    coverage=monitored_machines/total_machines if total_machines else 0
    st.progress(coverage,text=f"{monitored_machines}/{total_machines} thiết bị có dự đoán mới nhất")
    st.markdown(f'<div class="sm-statline"><span>Ngưỡng phân loại</span><strong>{PREDICTION_THRESHOLD:.2f}</strong></div></div>',unsafe_allow_html=True)

# Maintenance performance band
st.markdown('<div class="sm-section">Điều phối bảo trì</div>',unsafe_allow_html=True)
work_left,work_right=st.columns([.78,1.22],gap="large")
with work_left:
    st.markdown('<div class="sm-panel"><div class="sm-panel-title">Work order status</div><div class="sm-panel-sub">Tiến độ xử lý phiếu bảo trì</div>',unsafe_allow_html=True)
    for label,val in [("Chờ xử lý",pending_jobs),("Đang thực hiện",active_jobs),("Đã hoàn thành",completed_jobs)]:
        st.markdown(f'<div class="sm-statline"><span>{label}</span><strong>{val}</strong></div>',unsafe_allow_html=True)
    completion=completed_jobs/total_jobs if total_jobs else 0
    st.progress(completion,text=f"{completion*100:.0f}% hoàn thành" if total_jobs else "Chưa có phiếu bảo trì")
    st.markdown('</div>',unsafe_allow_html=True)
with work_right:
    st.markdown('<div class="sm-panel"><div class="sm-panel-title">Recent intelligence</div><div class="sm-panel-sub">Những dự đoán gần nhất đã được ghi nhận</div>',unsafe_allow_html=True)
    if not prediction_df.empty:
        for _,row in prediction_df.head(4).iterrows():
            name=row.get("machine_name") or row.get("machine_code") or ("Dự đoán " + str(row.get("source") or "thử nghiệm"))
            prob=float(row.get("failure_probability",0))*100
            when=str(row.get("created_at", ""))[:16]
            is_risk=int(row.get("predicted_failure",0))==1
            pill="red" if is_risk else "green"
            result="RISK FLAG" if is_risk else "NORMAL"
            st.markdown(f'<div class="sm-alert" style="background:#101c2b;border-color:#2a3b50"><div><div class="sm-alert-name">{name}</div><div class="sm-alert-meta">{when} · Probability {prob:.1f}%</div></div><span class="sm-pill {pill}">{result}</span></div>',unsafe_allow_html=True)
    else: st.markdown('<div class="sm-empty">Chưa có lịch sử dự đoán. Kết quả sẽ xuất hiện tại đây sau lần chạy đầu tiên.</div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)

# Queue table
st.markdown('<div class="sm-section">Hàng đợi công việc</div>',unsafe_allow_html=True)
if dashboard_maintenance:
    jobs=pd.DataFrame([{"Mã phiếu":f"WO-{r['id']:04d}","Thiết bị":r.get("machine_code") or "—","Công việc":r.get("title") or "—","Ưu tiên":str(r.get("priority") or "medium").upper(),"Trạng thái":{"pending":"Chờ xử lý","in_progress":"Đang thực hiện","completed":"Hoàn thành","cancelled":"Đã hủy"}.get(r.get("status"),r.get("status")),"Ngày dự kiến":r.get("scheduled_date") or "Chưa lên lịch"} for r in dashboard_maintenance[:8]])
    st.dataframe(jobs,width="stretch",hide_index=True)
else: st.markdown('<div class="sm-empty">Chưa có work order nào. Các phiếu được tạo trong phân hệ Quản lý bảo trì sẽ hiển thị tại đây.</div>',unsafe_allow_html=True)

# Navigation as a compact launchpad
st.markdown('<div class="sm-section">Phân hệ hệ thống</div>',unsafe_allow_html=True)
quick_pages=[("01","Quản lý thiết bị","Asset registry","pages/1_Device_Management.py"),("02","Dự đoán hỏng hóc","Machine learning","pages/2_Prediction.py"),("03","Đánh giá rủi ro","Risk intelligence","pages/3_Risk_Assessment.py"),("04","Lập kế hoạch bảo trì","Resource planning","pages/4_Maintenance_Planning.py"),("05","Giám sát & cảnh báo","Monitoring","pages/5_Monitoring.py"),("06","Quản lý bảo trì","Work orders","pages/6_Maintenance_Management.py")]
navcols=st.columns(3,gap="medium")
for i,(num,title,desc,path) in enumerate(quick_pages):
    with navcols[i%3]:
        st.markdown(f'<div class="sm-panel" style="padding:13px 15px;margin-bottom:8px"><div style="font-size:9px;color:#f4a62a;font-weight:900;letter-spacing:1px">MODULE {num}</div><div style="font-size:12px;color:#edf3fa;font-weight:800;margin:5px 0 2px">{title}</div><div style="font-size:10px;color:#8498ae">{desc}</div></div>',unsafe_allow_html=True)
        st.page_link(path,label=f"Mở {title}",width="stretch")

with st.expander("Dữ liệu nghiên cứu · AI4I 2020"):
    total=len(df); failures=int(df["Machine failure"].sum()); normal=total-failures
    st.caption("Các thống kê dưới đây thuộc bộ dữ liệu nghiên cứu dùng để huấn luyện/đánh giá mô hình, không phải thống kê tài sản vận hành.")
    d1,d2,d3=st.columns(3);d1.metric("Bản ghi",f"{total:,}");d2.metric("Bình thường",f"{normal:,}");d3.metric("Có lỗi",f"{failures:,}")
    st.dataframe(df.head(8),width="stretch",hide_index=True)
st.caption("SMART MAINTENANCE PLANNING  /  Risk-based maintenance decision support  /  Model outputs support decisions and do not guarantee machine failure.")
