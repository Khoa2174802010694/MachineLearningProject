"""Quản lý bảo trì thiết bị — Smart Maintenance Planning."""
import streamlit as st
st.set_page_config(page_title='Quản lý bảo trì thiết bị', page_icon="⚙️", layout="wide")
from src.app_shared import *  # shared model, configuration, database helpers and UI functions
from src.navigation import render_navigation

apply_shared_theme()
render_navigation('Quản lý bảo trì', related=None)

st.markdown('\n<style>\n:root{--sm-bg:#0b1220;--sm-panel:#111d2d;--sm-panel2:#162438;--sm-line:#344b64;--sm-text:#edf3fa;--sm-body:#c4d0dd;--sm-muted:#9aadc1;--sm-amber:#f4a62a;--sm-green:#39c994;--sm-red:#ff6570;}\n.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:var(--sm-bg)!important;color:var(--sm-text)!important;}\n.block-container{max-width:1600px;padding:1.35rem 2.2rem 3rem;}\n[data-testid="stSidebar"]{background:#0d1827!important;border-right:1px solid #26364a!important;}\n[data-testid="stSidebar"] *{color:#dce6f2!important;}\nh1,h2,h3,h4,h5,h6,[data-testid="stHeading"] *{color:#f2f6fb!important;}\n[data-testid="stMarkdownContainer"] p{color:#c4d0dd;}\n[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:#9aadc1!important;}\n[data-testid="stWidgetLabel"] *,[data-testid="stTextInput"] label,[data-testid="stNumberInput"] label,[data-testid="stSelectbox"] label,[data-testid="stTextArea"] label,[data-testid="stRadio"] label,[data-testid="stDateInput"] label,[data-testid="stFileUploader"] label{color:#d2dce7!important;}\n[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stMultiSelect"] [data-baseweb="select"]>div{background:#0d1826!important;color:#f2f6fb!important;-webkit-text-fill-color:#f2f6fb!important;border:1px solid #405873!important;}\n[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\n[data-testid="stSelectbox"] [data-baseweb="select"] *,[data-testid="stMultiSelect"] [data-baseweb="select"] *{color:#f2f6fb!important;}\n[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#17283d!important;color:#f2f6fb!important;}\n[role="option"]:hover{background:#2a405b!important;}\n[data-testid="stTabs"] [role="tab"]{color:#bdcad8!important;font-weight:750!important;}\n[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#ffc15c!important;border-bottom:2px solid #f4a62a!important;}\n[data-testid="stForm"],[data-testid="stExpander"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:15px!important;}\n[data-testid="stForm"]{padding:18px!important;}\n[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{background:#111d2d!important;color:#e5edf6!important;}\n[data-testid="stMetric"]{background:#162438!important;border:1px solid #344b64!important;border-radius:13px!important;padding:13px!important;}\n[data-testid="stMetricLabel"]{color:#a9bbce!important;}\n[data-testid="stMetricValue"]{color:#fff!important;}\n[data-testid="stDataFrame"]{background:#111d2d!important;border:1px solid #344b64!important;border-radius:13px!important;overflow:hidden;}\n[data-testid="stAlert"]{border-radius:12px!important;}\n[data-testid="stAlert"] p,[data-testid="stAlert"] span{color:#edf3fa!important;}\n[data-testid="stButton"] button,[data-testid="stFormSubmitButton"] button{border-radius:10px!important;font-weight:800!important;min-height:2.55rem;}\n[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#f4a62a!important;color:#111d2d!important;-webkit-text-fill-color:#111d2d!important;border:1px solid #f4a62a!important;opacity:1!important;}\n[data-testid="stButton"] button[kind="secondary"],[data-testid="stFormSubmitButton"] button[kind="secondary"]{background:#1a2b40!important;color:#edf3fa!important;-webkit-text-fill-color:#edf3fa!important;border:1px solid #405873!important;}\n[data-testid="stButton"] button:disabled,[data-testid="stFormSubmitButton"] button:disabled{background:#26364a!important;color:#9aadc1!important;-webkit-text-fill-color:#9aadc1!important;opacity:1!important;}\nhr{border-color:#293b50!important;}\n.sm-hero{position:relative;overflow:hidden;background:linear-gradient(118deg,#14253a 0%,#172d43 56%,#263d53 100%);border:1px solid #3a526b;border-radius:21px;padding:27px 31px;margin:0 0 20px;box-shadow:0 16px 42px #0004;}\n.sm-hero:after{content:"";position:absolute;right:-95px;top:-210px;width:390px;height:390px;border:1px solid #f4a62a44;border-radius:50%;box-shadow:0 0 0 34px #f4a62a0d,0 0 0 76px #f4a62a08,0 0 0 120px #f4a62a05;pointer-events:none;}\n.sm-kicker{position:relative;z-index:1;color:#ffc15c!important;font-size:10px;font-weight:900;letter-spacing:2px;text-transform:uppercase;}\n.sm-hero-title{position:relative;z-index:1;color:#fff!important;font-size:clamp(27px,3vw,40px);font-weight:850;letter-spacing:-1px;margin:7px 0;}\n.sm-hero-sub{position:relative;z-index:1;color:#d0dbe7!important;font-size:13px;line-height:1.65;max-width:900px;}\n.sm-section{display:flex;align-items:center;gap:10px;margin:23px 0 10px;color:#f0f4f9;font-size:14px;font-weight:850;}\n.sm-section:before{content:"";height:18px;width:3px;background:#f4a62a;border-radius:4px;}\n.sm-panel{background:linear-gradient(145deg,#142236,#111c2b);border:1px solid #344b64;border-radius:15px;padding:17px 19px;box-shadow:0 8px 25px #0002;}\n@media(max-width:850px){.block-container{padding:1rem;}.sm-hero{padding:22px;}.sm-hero-title{font-size:27px;}}\n</style>\n', unsafe_allow_html=True)


st.markdown("""
<div class="sm-hero">
  <div class="sm-kicker">SMART MAINTENANCE PLANNING · WORK ORDER CENTER</div>
  <div class="sm-hero-title">Quản lý bảo trì</div>
  <div class="sm-hero-sub">Tạo phiếu công việc, cập nhật tiến độ, đánh giá lại tình trạng máy sau bảo trì và đối chiếu kết quả dự đoán.</div>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------
# 1. THỐNG KÊ PHIẾU BẢO TRÌ
# -------------------------------------------------

records = get_maintenance_records(limit=500)

pending_count = sum(
    r["status"] == "pending" for r in records
)

progress_count = sum(
    r["status"] == "in_progress" for r in records
)

completed_count = sum(
    r["status"] == "completed" for r in records
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Tổng phiếu", len(records))
col2.metric("Chờ xử lý", pending_count)
col3.metric("Đang thực hiện", progress_count)
col4.metric("Đã hoàn thành", completed_count)

st.divider()

# -------------------------------------------------

status_labels = {
    "pending": "Chờ xử lý",
    "in_progress": "Đang thực hiện",
    "completed": "Đã hoàn thành",
    "cancelled": "Đã hủy"
}

priority_labels = {
    "low": "Thấp",
    "medium": "Trung bình",
    "high": "Cao",
    "critical": "Khẩn cấp"
}

st.markdown('<div class="sm-section">WORK ORDER WORKSPACE · Quy trình quản lý bảo trì</div>', unsafe_allow_html=True)
create_tab, manage_tab, recheck_tab, history_tab, compare_tab = st.tabs([
    "＋ Tạo phiếu",
    "▤ Danh sách & cập nhật",
    "◈ Đánh giá sau bảo trì",
    "↺ Lịch sử thiết bị",
    "⇄ Đối chiếu trước / sau",
])

with create_tab:
    # -------------------------------------------------

    st.subheader("Tạo phiếu bảo trì")

    machines = [
        m for m in get_all_machines()
        if m["status"] != "inactive"
    ]

    if machines:

        with st.form("create_maintenance_form"):

            selected_machine_id = st.selectbox(
                "Thiết bị cần bảo trì",
                options=[m["id"] for m in machines],
                format_func=lambda machine_id: next(
                    (
                        f'{m["machine_code"]} - {m["machine_name"]}'
                        for m in machines
                        if m["id"] == machine_id
                    ),
                    str(machine_id)
                )
            )

            title = st.text_input(
                "Tiêu đề công việc *",
                placeholder="Ví dụ: Kiểm tra tình trạng vận hành"
            )

            description = st.text_area(
                "Mô tả công việc",
                placeholder="Mô tả nội dung cần kiểm tra hoặc bảo trì..."
            )

            col1, col2 = st.columns(2)

            with col1:
                priority = st.selectbox(
                    "Mức ưu tiên",
                    ["low", "medium", "high", "critical"],
                    index=1,
                    format_func=lambda value: {
                        "low": "Thấp",
                        "medium": "Trung bình",
                        "high": "Cao",
                        "critical": "Khẩn cấp"
                    }[value]
                )

            with col2:
                scheduled_date = st.date_input(
                    "Ngày dự kiến bảo trì"
                )

            submitted = st.form_submit_button(
                "Tạo phiếu bảo trì",
                width="stretch"
            )

        if submitted:

            if not title.strip():
                st.error("Vui lòng nhập tiêu đề công việc.")

            else:
                try:
                    record_id = add_maintenance_record(
                        machine_id=selected_machine_id,
                        title=title,
                        description=description or None,
                        priority=priority,
                        scheduled_date=scheduled_date.isoformat()
                    )

                    st.success(
                        f"Đã tạo phiếu bảo trì #{record_id}."
                    )

                    st.rerun()

                except Exception as error:
                    st.error(
                        f"Không thể tạo phiếu bảo trì: {error}"
                    )

    else:
        st.warning(
            "Chưa có thiết bị đang hoạt động. "
            "Hãy đăng ký thiết bị trước khi tạo phiếu."
        )

    st.divider()

    # -------------------------------------------------

with manage_tab:
    # -------------------------------------------------

    st.subheader("Danh sách phiếu bảo trì")

    status_labels = {
        "pending": "Chờ xử lý",
        "in_progress": "Đang thực hiện",
        "completed": "Đã hoàn thành",
        "cancelled": "Đã hủy"
    }

    priority_labels = {
        "low": "Thấp",
        "medium": "Trung bình",
        "high": "Cao",
        "critical": "Khẩn cấp"
    }

    if records:

        display_records = []

        for record in records:
            display_records.append({
                "Mã phiếu": record["id"],
                "Mã thiết bị": record["machine_code"],
                "Tên thiết bị": record["machine_name"],
                "Công việc": record["title"],
                "Mức ưu tiên": priority_labels[record["priority"]],
                "Trạng thái": status_labels[record["status"]],
                "Ngày dự kiến": record["scheduled_date"] or "",
                "Ngày hoàn thành": record["completed_at"] or ""
            })

        st.dataframe(
            pd.DataFrame(display_records),
            width="stretch",
            hide_index=True
        )

        st.divider()

        # -------------------------------------------------
        # 4. CẬP NHẬT PHIẾU BẢO TRÌ
        # -------------------------------------------------

        st.subheader("Cập nhật phiếu bảo trì")

        selected_record_id = st.selectbox(
            "Chọn phiếu cần cập nhật",
            options=[r["id"] for r in records],
            format_func=lambda record_id: next(
                (
                    f'#{r["id"]} - {r["machine_code"]} - {r["title"]}'
                    for r in records
                    if r["id"] == record_id
                ),
                str(record_id)
            )
        )

        selected_record = next(
            r for r in records
            if r["id"] == selected_record_id
        )

        with st.form("update_maintenance_form"):

            new_status = st.selectbox(
                "Trạng thái",
                ["pending", "in_progress", "completed", "cancelled"],
                index=[
                    "pending",
                    "in_progress",
                    "completed",
                    "cancelled"
                ].index(selected_record["status"]),
                format_func=lambda value: status_labels[value]
            )

            new_priority = st.selectbox(
                "Mức ưu tiên",
                ["low", "medium", "high", "critical"],
                index=[
                    "low",
                    "medium",
                    "high",
                    "critical"
                ].index(selected_record["priority"]),
                format_func=lambda value: priority_labels[value]
            )

            new_description = st.text_area(
                "Mô tả",
                value=selected_record["description"] or ""
            )

            new_result_notes = st.text_area(
                "Kết quả kiểm tra / ghi chú sau bảo trì",
                value=selected_record["result_notes"] or ""
            )

            update_submitted = st.form_submit_button(
                "Lưu cập nhật",
                width="stretch"
            )

        if update_submitted:

            try:
                update_maintenance_record(
                    record_id=selected_record_id,
                    status=new_status,
                    priority=new_priority,
                    description=new_description,
                    result_notes=new_result_notes
                )

                st.success("Đã cập nhật phiếu bảo trì.")
                st.rerun()

            except Exception as error:
                st.error(
                    f"Không thể cập nhật phiếu: {error}"
                )

    else:
        st.info(
            "Chưa có phiếu bảo trì nào. "
            "Hãy tạo phiếu đầu tiên ở phía trên."
        )

    # -------------------------------------------------

with recheck_tab:
    # -------------------------------------------------

    st.divider()
    st.subheader("Đánh giá lại thiết bị sau bảo trì")
    st.caption(
        "Hoàn thành phiếu chỉ xác nhận công việc bảo trì đã kết thúc. "
        "Để xác nhận tình trạng thiết bị, cần nhập các thông số vận hành "
        "được đo lại sau bảo trì và chạy dự đoán mới."
    )

    completed_records = [r for r in records if r["status"] == "completed"]

    if completed_records:
        selected_recheck_record_id = st.selectbox(
            "Chọn phiếu bảo trì đã hoàn thành",
            options=[r["id"] for r in completed_records],
            format_func=lambda record_id: next(
                (
                    f'#{r["id"]} - {r["machine_code"]} - {r["title"]}'
                    for r in completed_records
                    if r["id"] == record_id
                ),
                str(record_id)
            ),
            key="post_maintenance_record_selector"
        )

        selected_recheck_record = next(
            r for r in completed_records
            if r["id"] == selected_recheck_record_id
        )
        recheck_machine_id = int(selected_recheck_record["machine_id"])
        recheck_machine = get_machine_by_id(recheck_machine_id)
        previous_readings = get_prediction_history(
            machine_id=recheck_machine_id, limit=1
        )

        if recheck_machine is not None:
            if previous_readings:
                previous = previous_readings[0]
                st.info(
                    f'Đang đánh giá lại **{recheck_machine["machine_code"]}**. '
                    "Các giá trị bên dưới được điền từ lần dự đoán gần nhất "
                    "để tham khảo. Hãy thay bằng số đo thực tế sau bảo trì."
                )
                default_air = float(previous["air_temperature"])
                default_process = float(previous["process_temperature"])
                default_speed = float(previous["rotational_speed"])
                default_torque = float(previous["torque"])
                default_wear = float(previous["tool_wear"])
            else:
                st.warning(
                    "Thiết bị chưa có thông số dự đoán trước đó. "
                    "Hãy nhập số đo thực tế sau bảo trì."
                )
                default_air, default_process = 300.0, 310.0
                default_speed, default_torque, default_wear = 1500.0, 40.0, 100.0

            st.markdown(
                f'**Thiết bị:** `{recheck_machine["machine_code"]}` · '
                f'**Loại máy:** `{recheck_machine["machine_type"]}` · '
                f'**Phiếu:** `#{selected_recheck_record_id}`'
            )

            with st.form("post_maintenance_recheck_form"):
                recheck_col1, recheck_col2 = st.columns(2)
                with recheck_col1:
                    st.text_input(
                        "Loại máy",
                        value=recheck_machine["machine_type"],
                        disabled=True
                    )
                    recheck_air = st.number_input(
                        "Nhiệt độ không khí (K)", 250.0, 350.0,
                        value=default_air, step=0.1
                    )
                    recheck_process = st.number_input(
                        "Nhiệt độ quy trình (K)", 250.0, 400.0,
                        value=default_process, step=0.1
                    )
                with recheck_col2:
                    recheck_speed = st.number_input(
                        "Tốc độ quay (rpm)", 100.0, 5000.0,
                        value=default_speed, step=10.0
                    )
                    recheck_torque = st.number_input(
                        "Mô-men xoắn (Nm)", 0.0, 100.0,
                        value=default_torque, step=0.1
                    )
                    recheck_wear = st.number_input(
                        "Độ mài mòn dụng cụ (phút)", 0.0, 300.0,
                        value=default_wear, step=1.0
                    )

                recheck_submitted = st.form_submit_button(
                    "Chạy đánh giá sau bảo trì",
                    width="stretch"
                )

            if recheck_submitted:
                recheck_input = pd.DataFrame([{
                    "Type": recheck_machine["machine_type"],
                    "Air temperature [K]": recheck_air,
                    "Process temperature [K]": recheck_process,
                    "Rotational speed [rpm]": recheck_speed,
                    "Torque [Nm]": recheck_torque,
                    "Tool wear [min]": recheck_wear
                }])

                try:
                    recheck_predictions, recheck_probabilities = run_prediction(
                        model, recheck_input, PREDICTION_THRESHOLD
                    )
                    recheck_prediction = int(recheck_predictions[0])
                    recheck_probability = float(recheck_probabilities[0])

                    recheck_prediction_id = save_prediction(
                        machine_id=recheck_machine_id,
                        input_data=recheck_input.iloc[0].to_dict(),
                        probability=recheck_probability,
                        prediction=recheck_prediction,
                        threshold=PREDICTION_THRESHOLD,
                        source="monitoring",
                        model_name="XGBoost"
                    )

                    st.markdown("#### Kết quả đánh giá sau bảo trì")
                    result_col1, result_col2 = st.columns([2, 1])
                    with result_col1:
                        if recheck_prediction == 0:
                            st.success(
                                "ĐÁNH GIÁ MỚI: CHƯA PHÁT HIỆN NGUY CƠ HỎNG. "
                                "Cảnh báo cũ sẽ không còn là trạng thái mới nhất."
                            )
                        else:
                            st.error(
                                "ĐÁNH GIÁ MỚI: VẪN CÓ NGUY CƠ HỎNG. "
                                "Thiết bị tiếp tục nằm trong danh sách cảnh báo."
                            )
                    with result_col2:
                        st.metric(
                            "Xác suất hỏng mới",
                            f"{recheck_probability * 100:.2f}%"
                        )

                    st.caption(
                        f"Đã lưu lần đánh giá mới #{recheck_prediction_id}. "
                        "Thông số hồ sơ thiết bị không bị thay đổi; đây là một "
                        "bản ghi đo lường/dự đoán mới trong lịch sử."
                    )
                except Exception as error:
                    st.error(f"Không thể đánh giá lại thiết bị: {error}")
        else:
            st.warning("Không tìm thấy hồ sơ thiết bị của phiếu đã chọn.")
    else:
        st.info(
            "Chưa có phiếu bảo trì hoàn thành. Khi có phiếu hoàn thành, "
            "khu vực đánh giá lại sẽ xuất hiện tại đây."
        )

    # -------------------------------------------------

with history_tab:
    # -------------------------------------------------

    st.divider()
    st.subheader("Lịch sử bảo trì theo thiết bị")

    history_machines = get_all_machines()

    if history_machines:
        history_machine_id = st.selectbox(
            "Chọn thiết bị để xem lịch sử bảo trì",
            options=[m["id"] for m in history_machines],
            format_func=lambda machine_id: next(
                (
                    f'{m["machine_code"]} - {m["machine_name"]}'
                    for m in history_machines
                    if m["id"] == machine_id
                ),
                str(machine_id)
            ),
            key="maintenance_history_machine"
        )

        machine_maintenance_history = get_maintenance_records(
            machine_id=history_machine_id,
            limit=500
        )

        if machine_maintenance_history:
            machine_history_display = []

            for record in machine_maintenance_history:
                machine_history_display.append({
                    "Mã phiếu": record["id"],
                    "Công việc": record["title"],
                    "Mô tả": record["description"] or "",
                    "Mức ưu tiên": priority_labels.get(
                        record["priority"], record["priority"]
                    ),
                    "Trạng thái": status_labels.get(
                        record["status"], record["status"]
                    ),
                    "Ngày tạo": record["created_at"],
                    "Ngày dự kiến": record["scheduled_date"] or "",
                    "Ngày hoàn thành": record["completed_at"] or "",
                    "Kết quả / ghi chú": record["result_notes"] or ""
                })

            st.dataframe(
                pd.DataFrame(machine_history_display),
                width="stretch",
                hide_index=True
            )
        else:
            st.info(
                "Thiết bị này chưa có phiếu bảo trì nào."
            )
    else:
        st.info(
            "Chưa có hồ sơ thiết bị để tra cứu lịch sử bảo trì."
        )


    # -------------------------------------------------

with compare_tab:
    # -------------------------------------------------

    st.divider()
    st.subheader("Đối chiếu trước và sau bảo trì")
    st.caption(
        "Chọn một phiếu đã hoàn thành để so sánh lần dự đoán gần nhất "
        "trước khi hoàn thành với lần đánh giá đầu tiên sau đó."
    )

    completed_for_detail = [
        r for r in records
        if r["status"] == "completed" and r["completed_at"]
    ]

    if completed_for_detail:
        compare_record_id = st.selectbox(
            "Phiếu cần đối chiếu",
            options=[r["id"] for r in completed_for_detail],
            format_func=lambda rid: next(
                f'#{r["id"]} - {r["machine_code"]} - {r["title"]}'
                for r in completed_for_detail if r["id"] == rid
            ),
            key="maintenance_before_after_selector"
        )
        compare_record = next(r for r in completed_for_detail if r["id"] == compare_record_id)
        comparison = get_maintenance_comparison(compare_record)

        if comparison is None:
            st.warning(
                "Chưa có bản ghi dự đoán trước thời điểm hoàn thành phiếu. "
                "Không thể lập so sánh cho phiếu này."
            )
        else:
            before_row = comparison["before"]
            after_row = comparison["after"]
            before_prob = float(before_row["failure_probability"])
            before_pred = int(before_row["predicted_failure"])

            st.markdown(
                f'**Thiết bị:** `{compare_record["machine_code"]}` · '
                f'**Hoàn thành phiếu:** `{compare_record["completed_at"]}`'
            )
            before_col, after_col = st.columns(2)
            with before_col:
                st.markdown("#### Trước bảo trì")
                st.metric("Xác suất hỏng", f"{before_prob * 100:.2f}%")
                st.caption(f'Bản ghi #{int(before_row["id"])} · {before_row["created_at"]}')
                if before_pred:
                    st.error("Có nguy cơ hỏng")
                else:
                    st.success("Chưa phát hiện nguy cơ")
            with after_col:
                st.markdown("#### Sau bảo trì")
                if after_row is not None:
                    after_prob = float(after_row["failure_probability"])
                    after_pred = int(after_row["predicted_failure"])
                    st.metric(
                        "Xác suất hỏng",
                        f"{after_prob * 100:.2f}%",
                        delta=f"{(after_prob - before_prob) * 100:+.2f} điểm %",
                        delta_color="inverse"
                    )
                    st.caption(f'Bản ghi #{int(after_row["id"])} · {after_row["created_at"]}')
                    if after_pred:
                        st.error("Vẫn có nguy cơ hỏng · cần tiếp tục kiểm tra")
                    else:
                        st.success("Chưa phát hiện nguy cơ theo lần đánh giá mới")
                else:
                    st.metric("Xác suất hỏng", "Chưa đánh giá")
                    st.warning(
                        "Phiếu đã hoàn thành nhưng chưa có dự đoán mới sau thời điểm hoàn thành. "
                        "Hãy nhập số đo thực tế tại mục Đánh giá lại thiết bị sau bảo trì."
                    )

            if after_row is not None:
                comparison_chart = pd.DataFrame({
                    "Giai đoạn": ["Trước bảo trì", "Sau bảo trì"],
                    "Xác suất hỏng (%)": [before_prob * 100, float(after_row["failure_probability"]) * 100]
                })
                fig, ax = plt.subplots(figsize=(7, 3.2))
                bars = ax.bar(
                    comparison_chart["Giai đoạn"],
                    comparison_chart["Xác suất hỏng (%)"],
                    color=["#e58a22", "#ffc533"],
                    width=0.48
                )
                ax.set_ylim(0, 100)
                ax.set_ylabel("Xác suất mô hình (%)")
                ax.grid(axis="y", alpha=.2)
                ax.set_axisbelow(True)
                for bar, value in zip(bars, comparison_chart["Xác suất hỏng (%)"]):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5, f"{value:.2f}%", ha="center", color="#f2f3f4")
                fig.tight_layout()
                st.pyplot(fig, width="stretch")
                plt.close(fig)
                st.caption(
                    "Diễn giải: mức thay đổi là chênh lệch giữa hai xác suất do mô hình ước lượng. "
                    "Không thể kết luận việc bảo trì là nguyên nhân duy nhất làm xác suất thay đổi."
                )
    else:
        st.info("Chưa có phiếu bảo trì hoàn thành để đối chiếu.")

st.markdown(r"""
<style>
/* FINAL CONTRAST OVERRIDE — Maintenance Management */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] > div > div,
[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [role="alert"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: #17283d !important;
    background-color: #17283d !important;
    background-image: none !important;
    border: 1px solid #405873 !important;
    border-radius: 11px !important;
    color: #f2f6fb !important;
    opacity: 1 !important;
    box-shadow: none !important;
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

/* Severity cues use a strong left border while keeping one readable dark surface. */
[data-testid="stAlert"]:has([data-testid="stAlertIconSuccess"]) {
    border-left: 4px solid #39c994 !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertIconWarning"]) {
    border-left: 4px solid #f4a62a !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertIconError"]) {
    border-left: 4px solid #ff6570 !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertIconInfo"]) {
    border-left: 4px solid #68a9ff !important;
}

/* Tabs and helper text remain readable on the shared dark canvas. */
[data-testid="stTabs"] [role="tab"] {
    color: #d4deea !important;
    opacity: 1 !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #ffc15c !important;
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] * {
    color: #aebed0 !important;
    opacity: 1 !important;
}

/* Ensure fields and disabled controls do not inherit washed-out text. */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #0d1826 !important;
    color: #f2f6fb !important;
    -webkit-text-fill-color: #f2f6fb !important;
    border-color: #405873 !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-baseweb="popover"], [data-baseweb="menu"], [role="option"] {
    color: #f2f6fb !important;
}
[data-testid="stButton"] button:disabled,
[data-testid="stFormSubmitButton"] button:disabled {
    background: #26364a !important;
    color: #c4d0dd !important;
    -webkit-text-fill-color: #c4d0dd !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown(r"""
<style>
/* FIX: remove the nested/double alert box.
   Keep one visible container on the outer Streamlit alert only. */
[data-testid="stAlert"] {
    background: #17283d !important;
    background-color: #17283d !important;
    border: 1px solid #405873 !important;
    border-radius: 11px !important;
    padding: 0.65rem 0.9rem !important;
    box-shadow: none !important;
    opacity: 1 !important;
}

/* Inner Streamlit/BaseWeb wrappers must not draw another box. */
[data-testid="stAlert"] > div,
[data-testid="stAlert"] > div > div,
[data-testid="stAlert"] [data-baseweb="notification"],
[data-testid="stAlert"] [role="alert"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: transparent !important;
    background-color: transparent !important;
    background-image: none !important;
    border: 0 !important;
    outline: 0 !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    color: #f2f6fb !important;
    opacity: 1 !important;
}

/* Keep message text readable without adding borders to its children. */
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] li,
[data-testid="stAlert"] a {
    color: #f2f6fb !important;
    -webkit-text-fill-color: #f2f6fb !important;
    opacity: 1 !important;
    text-shadow: none !important;
    border: 0 !important;
    box-shadow: none !important;
}
[data-testid="stAlert"] svg,
[data-testid="stAlert"] svg *,
[data-testid="stAlert"] path {
    color: #ffc15c !important;
    fill: #ffc15c !important;
    stroke: #ffc15c !important;
}
</style>
""", unsafe_allow_html=True)
