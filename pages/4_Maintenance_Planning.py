"""
Maintenance Planning page - constrained, risk-based maintenance selection.

Destination:
    pages/4_Maintenance_Planning.py

All cost, labor, and effectiveness values are scenario assumptions entered
by the user. The optimizer is an operations-research solver, not an ML model.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.database import (
    get_connection,
    get_all_machines,
    add_maintenance_record,
)
from src.risk_explanation import predict_failure_probabilities
from src.optimization import optimize_maintenance_plan


st.set_page_config(
    page_title="Maintenance Planning | Smart Maintenance Planning",
    page_icon="🛠️",
    layout="wide",
)

from src.navigation import render_navigation
render_navigation('Lập kế hoạch bảo trì')


st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)


def _latest_machine_candidates() -> pd.DataFrame:
    """Load configured machines with a latest prediction and infer with tuned RF."""
    query = """
        SELECT
            m.id AS machine_id,
            m.machine_code,
            m.machine_name,
            m.machine_type,
            rp.criticality_level,
            rp.failure_impact,
            rp.currency_unit,
            p.air_temperature,
            p.process_temperature,
            p.rotational_speed,
            p.torque,
            p.tool_wear,
            p.created_at AS prediction_created_at
        FROM machines AS m
        INNER JOIN machine_risk_profiles AS rp
            ON rp.machine_id = m.id
        INNER JOIN prediction_history AS p
            ON p.id = (
                SELECT p2.id
                FROM prediction_history AS p2
                WHERE p2.machine_id = m.id
                ORDER BY p2.created_at DESC, p2.id DESC
                LIMIT 1
            )
        WHERE m.status != 'inactive'
        ORDER BY m.machine_code
    """
    with get_connection() as connection:
        rows = connection.execute(query).fetchall()

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame([dict(row) for row in rows])
    features = pd.DataFrame({
        "Type": df["machine_type"],
        "Air temperature [K]": df["air_temperature"].astype(float),
        "Process temperature [K]": df["process_temperature"].astype(float),
        "Rotational speed [rpm]": df["rotational_speed"].astype(float),
        "Torque [Nm]": df["torque"].astype(float),
        "Tool wear [min]": df["tool_wear"].astype(float),
    })
    df["failure_probability"] = predict_failure_probabilities(features)
    df["expected_loss"] = df["failure_probability"] * df["failure_impact"]
    return df


def _money(value: float, currency: str) -> str:
    return f"{value:,.0f} {currency}"


def _card(label: str, value: str, note: str, color: str) -> None:
    st.markdown(
        f"""
        <div class="mp-card" style="border-top:3px solid {color}">
            <div class="mp-label">{label}</div>
            <div class="mp-value">{value}</div>
            <div class="mp-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _strategy_table(result: dict, currency: str) -> pd.DataFrame:
    return pd.DataFrame([{
        "Chiến lược": result["strategy"],
        "Số máy chọn": result["selected_count"],
        "Chi phí": _money(result["total_cost"], currency),
        "Nhân công (giờ)": round(result["total_labor_hours"], 2),
        "Lợi ích ước tính": _money(result["total_estimated_benefit"], currency),
        "Ngân sách": "Đạt" if result["budget_feasible"] else "Vượt",
        "Nhân lực": "Đạt" if result["labor_feasible"] else "Vượt",
    }])


# ---------------------------------------------------------------------
# Header and data
# ---------------------------------------------------------------------

st.markdown("""
<div class="sm-hero">
  <div class="sm-kicker">SMART MAINTENANCE PLANNING · DECISION OPTIMIZATION</div>
  <div class="sm-hero-title">Lập kế hoạch bảo trì</div>
  <div class="sm-hero-sub">Phân bổ ngân sách và thời gian nhân công để lựa chọn tổ hợp công việc mang lại mức giảm Expected Loss ước tính cao nhất.</div>
</div>
""", unsafe_allow_html=True)
st.markdown(
    '<div class="mp-info"><b>Nguyên tắc:</b> Machine Learning ước tính xác suất hỏng. '
    'Bộ tối ưu hóa chọn các công việc bảo trì trong giới hạn ngân sách và nhân lực. '
    'Chi phí, thời lượng và hiệu quả bảo trì là giả định kịch bản do người dùng nhập, '
    'không phải dữ liệu được AI4I cung cấp.</div>',
    unsafe_allow_html=True,
)

try:
    candidates = _latest_machine_candidates()
except Exception as error:
    st.error(f"Không thể tải danh sách ứng viên bảo trì: {error}")
    st.stop()

if candidates.empty:
    st.warning(
        "Chưa có thiết bị nào đồng thời có hồ sơ rủi ro và lịch sử dự đoán. "
        "Hãy cấu hình hồ sơ trong Risk Assessment và thực hiện dự đoán trước."
    )
    st.stop()

currencies = sorted(candidates["currency_unit"].dropna().unique().tolist())
if len(currencies) > 1:
    st.warning(
        "Hệ thống phát hiện nhiều đơn vị tiền tệ. Hãy chọn một đơn vị để lập "
        "kế hoạch; các thiết bị dùng đơn vị khác sẽ không được đưa vào kịch bản này."
    )

# ---------------------------------------------------------------------
# Scenario setup
# ---------------------------------------------------------------------

st.markdown('<div class="sm-section">01 · THIẾT LẬP KỊCH BẢN & NGUỒN LỰC</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="mp-caption">Nhập giới hạn nguồn lực và giả định cho từng công việc bảo trì.</div>',
    unsafe_allow_html=True,
)

control1, control2, control3 = st.columns([1, 1, 1])
with control1:
    selected_currency = st.selectbox(
        "Đơn vị tiền tệ của kịch bản",
        options=currencies,
        key="planning_currency",
    )
with control2:
    budget = st.number_input(
        f"Ngân sách tối đa ({selected_currency})",
        min_value=0.0,
        value=10_000_000.0,
        step=1_000_000.0,
        key="planning_budget",
    )
with control3:
    available_labor_hours = st.number_input(
        "Tổng nhân công khả dụng (giờ)",
        min_value=0.0,
        value=16.0,
        step=1.0,
        key="planning_labor",
    )

scenario_candidates = candidates[
    candidates["currency_unit"] == selected_currency
].copy()

if scenario_candidates.empty:
    st.info("Không có thiết bị thuộc đơn vị tiền tệ đang chọn.")
    st.stop()

if len(scenario_candidates) < len(candidates):
    st.caption(
        f"Kịch bản đang sử dụng {len(scenario_candidates)}/{len(candidates)} thiết bị. "
        "Các thiết bị có đơn vị tiền tệ khác đã được loại khỏi phép tính."
    )

st.markdown("**Danh sách công việc và giả định bảo trì**")
st.caption(
    "Có thể chỉnh sửa chi phí, số giờ nhân công và hiệu quả giả định. "
    "Hiệu quả 0.80 nghĩa là giả định bảo trì giúp giảm 80% Expected Loss của máy."
)

editor_source = pd.DataFrame({
    "machine_id": scenario_candidates["machine_id"].astype(int),
    "Mã thiết bị": scenario_candidates["machine_code"].astype(str),
    "Tên thiết bị": scenario_candidates["machine_name"].astype(str),
    "Xác suất hỏng (%)": (
        scenario_candidates["failure_probability"] * 100
    ).round(2),
    "Expected Loss": scenario_candidates["expected_loss"].round(0),
    "Chi phí bảo trì": 1_000_000.0,
    "Nhân công (giờ)": 4.0,
    "Hiệu quả giả định": 0.80,
})

with st.form("maintenance_planning_form"):
    edited = st.data_editor(
        editor_source,
        width="stretch",
        hide_index=True,
        disabled=[
            "machine_id",
            "Mã thiết bị",
            "Tên thiết bị",
            "Xác suất hỏng (%)",
            "Expected Loss",
        ],
        column_config={
            "machine_id": None,
            "Xác suất hỏng (%)": st.column_config.NumberColumn(
                "Xác suất hỏng (%)", format="%.2f%%"
            ),
            "Expected Loss": st.column_config.NumberColumn(
                f"Expected Loss ({selected_currency})", format="localized"
            ),
            "Chi phí bảo trì": st.column_config.NumberColumn(
                f"Chi phí bảo trì ({selected_currency})",
                min_value=0,
                step=100_000,
                format="localized",
            ),
            "Nhân công (giờ)": st.column_config.NumberColumn(
                "Nhân công (giờ)", min_value=0, step=0.5, format="%.1f"
            ),
            "Hiệu quả giả định": st.column_config.NumberColumn(
                "Hiệu quả giả định",
                min_value=0.0,
                max_value=1.0,
                step=0.05,
                format="%.2f",
            ),
        },
        key="maintenance_task_editor",
    )
    submitted = st.form_submit_button(
        "Tối ưu kế hoạch bảo trì",
        type="primary",
        width="stretch",
    )

# Streamlit reruns the whole page when the user clicks the button below.
# Keep the submitted editor data so that this rerun can rebuild the same plan.
if submitted:
    st.session_state["maintenance_plan_edited"] = edited.copy()
    st.session_state["maintenance_plan_currency"] = selected_currency
    st.session_state["maintenance_plan_budget"] = float(budget)
    st.session_state["maintenance_plan_labor"] = float(available_labor_hours)
elif "maintenance_plan_edited" in st.session_state:
    edited = st.session_state["maintenance_plan_edited"].copy()
    selected_currency = st.session_state["maintenance_plan_currency"]
    budget = st.session_state["maintenance_plan_budget"]
    available_labor_hours = st.session_state["maintenance_plan_labor"]
else:
    st.info(
        "Kiểm tra các giả định, sau đó nhấn **Tối ưu kế hoạch bảo trì** "
        "để so sánh ba chiến lược lựa chọn."
    )
    st.stop()

# ---------------------------------------------------------------------
# Optimize
# ---------------------------------------------------------------------

tasks = pd.DataFrame({
    "machine_id": edited["machine_id"].astype(int),
    "machine_code": edited["Mã thiết bị"].astype(str),
    "failure_probability": (
        edited["Xác suất hỏng (%)"].astype(float) / 100.0
    ),
    "failure_impact": scenario_candidates.set_index("machine_id")
        .loc[edited["machine_id"].astype(int), "failure_impact"].to_numpy(),
    "maintenance_cost": pd.to_numeric(
        edited["Chi phí bảo trì"], errors="coerce"
    ),
    "labor_hours": pd.to_numeric(
        edited["Nhân công (giờ)"], errors="coerce"
    ),
    "effectiveness": pd.to_numeric(
        edited["Hiệu quả giả định"], errors="coerce"
    ),
})

try:
    results = optimize_maintenance_plan(
        tasks=tasks,
        budget=budget,
        available_labor_hours=available_labor_hours,
    )
except Exception as error:
    st.error(f"Không thể tối ưu kế hoạch: {error}")
    st.stop()

optimal = results["optimal"]
selected_ids = set(optimal["selected_machine_ids"])

# ---------------------------------------------------------------------
# Decision workspace: results, strategy comparison, and explicit work-order creation.
st.markdown('<div class="sm-section">DECISION WORKSPACE · Kết quả và hành động tiếp theo</div>', unsafe_allow_html=True)
result_tab, strategy_tab, workorder_tab = st.tabs([
    "◈ Phương án tối ưu",
    "⇄ So sánh chiến lược",
    "＋ Tạo phiếu bảo trì",
])

with result_tab:
    # ---------------------------------------------------------------------

    st.divider()
    st.markdown('<div class="sm-section">02 · KẾT QUẢ TỐI ƯU HÓA</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="mp-caption">Phương án tối ưu được tìm bằng quy hoạch nguyên nhị phân '
        'với hai ràng buộc nguồn lực.</div>',
        unsafe_allow_html=True,
    )

    r1, r2, r3, r4 = st.columns(4)
    with r1:
        _card(
            "CÔNG VIỆC ĐƯỢC CHỌN",
            str(optimal["selected_count"]),
            f"Trên {len(tasks)} ứng viên",
            "#2563EB",
        )
    with r2:
        _card(
            "TỔNG CHI PHÍ",
            _money(optimal["total_cost"], selected_currency),
            f"Ngân sách: {_money(budget, selected_currency)}",
            "#D99018",
        )
    with r3:
        _card(
            "NHÂN CÔNG SỬ DỤNG",
            f'{optimal["total_labor_hours"]:,.1f} giờ',
            f"Có sẵn: {available_labor_hours:,.1f} giờ",
            "#0F9D91",
        )
    with r4:
        _card(
            "LỢI ÍCH ƯỚC TÍNH",
            _money(optimal["total_estimated_benefit"], selected_currency),
            "Expected Loss được giả định giảm",
            "#D84B55",
        )

    budget_used = (
        optimal["total_cost"] / budget * 100 if budget > 0 else 0.0
    )
    labor_used = (
        optimal["total_labor_hours"] / available_labor_hours * 100
        if available_labor_hours > 0 else 0.0
    )
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Mức sử dụng ngân sách**")
        st.progress(min(budget_used / 100, 1.0))
        st.caption(
            f"{budget_used:.1f}% · còn {_money(max(budget - optimal['total_cost'], 0), selected_currency)}"
        )
    with g2:
        st.markdown("**Mức sử dụng nhân lực**")
        st.progress(min(labor_used / 100, 1.0))
        st.caption(
            f"{labor_used:.1f}% · còn {max(available_labor_hours - optimal['total_labor_hours'], 0):.1f} giờ"
        )

    # Task-level selected / excluded explanation.
    optimal_tasks = optimal["tasks"].copy()
    optimal_tasks["Quyết định"] = optimal_tasks["selected"].map(
        {True: "Được chọn", False: "Chưa chọn"}
    )
    optimal_tasks["Lợi ích ước tính"] = optimal_tasks["estimated_benefit"].round(0)
    optimal_tasks["Chi phí"] = optimal_tasks["maintenance_cost"].round(0)

    selected_display = optimal_tasks[[
        "machine_code", "Quyết định", "expected_loss",
        "maintenance_cost", "labor_hours", "effectiveness",
        "Lợi ích ước tính",
    ]].rename(columns={
        "machine_code": "Thiết bị",
        "expected_loss": "Expected Loss",
        "maintenance_cost": "Chi phí bảo trì",
        "labor_hours": "Nhân công (giờ)",
        "effectiveness": "Hiệu quả",
    })
    st.markdown("**Quyết định cho từng thiết bị**")
    st.dataframe(selected_display, width="stretch", hide_index=True)

    not_selected = optimal_tasks[~optimal_tasks["selected"]]
    if not not_selected.empty:
        st.markdown("**Vì sao một số thiết bị chưa được chọn?**")
        for _, row in not_selected.iterrows():
            reasons = []
            if row["maintenance_cost"] > budget:
                reasons.append("chi phí riêng lẻ vượt ngân sách")
            if row["labor_hours"] > available_labor_hours:
                reasons.append("thời lượng riêng lẻ vượt nhân lực")
            if (
                optimal["total_cost"] + row["maintenance_cost"] > budget
                or optimal["total_labor_hours"] + row["labor_hours"]
                > available_labor_hours
            ):
                reasons.append("không còn đủ nguồn lực sau khi chọn tổ hợp tối ưu")
            reason_text = "; ".join(dict.fromkeys(reasons)) or (
                "lợi ích biên không cải thiện phương án tối ưu trong giới hạn hiện tại"
            )
            st.caption(f"• {row['machine_code']}: {reason_text}.")


    # ---------------------------------------------------------------------

with strategy_tab:
    # ---------------------------------------------------------------------

    st.divider()
    st.markdown('<div class="sm-section">03 · SO SÁNH CHIẾN LƯỢC</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="mp-caption">So sánh nghiệm tối ưu với hai chiến lược tham lam '
        'trên cùng dữ liệu và cùng giới hạn nguồn lực.</div>',
        unsafe_allow_html=True,
    )

    comparison_rows = []
    for key in ["optimal", "highest_expected_loss", "benefit_per_cost"]:
        item = results[key]
        comparison_rows.append({
            "Chiến lược": item["strategy"],
            "Số máy chọn": item["selected_count"],
            "Chi phí": _money(item["total_cost"], selected_currency),
            "Nhân công (giờ)": round(item["total_labor_hours"], 2),
            "Lợi ích ước tính": _money(
                item["total_estimated_benefit"], selected_currency
            ),
            "Ngân sách": "Đạt" if item["budget_feasible"] else "Vượt",
            "Nhân lực": "Đạt" if item["labor_feasible"] else "Vượt",
        })

    comparison_df = pd.DataFrame(comparison_rows)
    st.dataframe(comparison_df, width="stretch", hide_index=True)

    benefit_values = pd.DataFrame({
        "Chiến lược": [
            results["optimal"]["strategy"],
            results["highest_expected_loss"]["strategy"],
            results["benefit_per_cost"]["strategy"],
        ],
        "Lợi ích ước tính": [
            results["optimal"]["total_estimated_benefit"],
            results["highest_expected_loss"]["total_estimated_benefit"],
            results["benefit_per_cost"]["total_estimated_benefit"],
        ],
    }).set_index("Chiến lược")
    st.bar_chart(
        benefit_values,
        horizontal=True,
        color="#F4A62A",
        x_label=f"Lợi ích ước tính ({selected_currency})",
        y_label="Chiến lược",
    )

    st.caption(
        "Lợi ích ước tính = xác suất hỏng × thiệt hại giả định × hiệu quả bảo trì giả định. "
        "Đây là kết quả mô phỏng kịch bản, không phải khoản tiết kiệm đã đo được tại nhà máy."
    )


    # ---------------------------------------------------------------------

with workorder_tab:
    # ---------------------------------------------------------------------

    st.divider()
    st.markdown('<div class="sm-section">04 · XÁC NHẬN & TẠO PHIẾU BẢO TRÌ</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="mp-caption">Chỉ tạo phiếu khi bạn chủ động xác nhận. '
        'Các phiếu được tạo ở trạng thái pending trong bảng maintenance_records.</div>',
        unsafe_allow_html=True,
    )

    if not selected_ids:
        st.info("Phương án hiện tại không chọn công việc nào. Hãy tăng nguồn lực hoặc điều chỉnh giả định.")
    else:
        selected_task_rows = optimal_tasks[optimal_tasks["selected"]]
        st.write(
            "Thiết bị được đề xuất: "
            + ", ".join(selected_task_rows["machine_code"].astype(str).tolist())
        )

        if st.button(
            "Tạo phiếu bảo trì cho các thiết bị được chọn",
            type="primary",
            width="stretch",
            key="create_maintenance_records",
        ):
            created = []
            try:
                for _, row in selected_task_rows.iterrows():
                    machine_id = int(row["machine_id"])
                    machine = candidates[
                        candidates["machine_id"] == machine_id
                    ].iloc[0]
                    # Reuse the model's documented classification threshold,
                    # rather than inventing a new maintenance-priority threshold.
                    priority = (
                        "high"
                        if float(machine["failure_probability"]) >= 0.50
                        else "medium"
                    )
                    record_id = add_maintenance_record(
                        machine_id=machine_id,
                        title="Bảo trì theo kế hoạch tối ưu",
                        description=(
                            f"Kịch bản đề xuất: chi phí giả định "
                            f"{row['maintenance_cost']:,.0f} {selected_currency}; "
                            f"nhân công {row['labor_hours']:,.1f} giờ; "
                            f"hiệu quả giả định {row['effectiveness']:.0%}. "
                            "Cần xác nhận và lập lịch thực tế trước khi thực hiện."
                        ),
                        priority=priority,
                    )
                    created.append(record_id)

                st.success(
                    f"Đã tạo {len(created)} phiếu bảo trì. ID: "
                    + ", ".join(map(str, created))
                )
            except Exception as error:
                st.error(
                    f"Đã tạo {len(created)} phiếu trước khi gặp lỗi: {error}. "
                    "Kiểm tra danh sách phiếu bảo trì để tránh tạo trùng khi thử lại."
                )

    st.divider()
    st.caption(
        "SMART MAINTENANCE PLANNING · Maintenance Planning | "
        "SciPy MILP · Các tham số bảo trì là giả định kịch bản do người dùng cấu hình."
    )

