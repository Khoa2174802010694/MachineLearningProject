# SmartMaintenancePlanning
## Hệ thống hỗ trợ lập kế hoạch bảo trì máy móc dựa trên đánh giá rủi ro bằng học máy

**Học phần:** Học máy và ứng dụng  
**Đề tài:** Hệ thống hỗ trợ lập kế hoạch bảo trì máy móc dựa trên đánh giá rủi ro bằng học máy  
**Sinh viên thực hiện:** Trần Anh Minh Khoa  
**Giảng viên hướng dẫn:** Nguyễn Thái Anh  
**Trường:** Khoa Công nghệ Thông tin, Trường Đại học Văn Lang

SmartMaintenancePlanning là hệ thống nguyên mẫu hỗ trợ quy trình bảo trì dựa trên dữ liệu. Hệ thống kết hợp mô hình học máy để ước lượng nguy cơ hỏng, giải thích kết quả bằng SHAP, đánh giá tổn thất kỳ vọng (Expected Loss) và tối ưu lựa chọn công việc bảo trì theo giới hạn ngân sách và nhân công. Ứng dụng cung cấp giao diện quản lý thiết bị, dự đoán, đánh giá rủi ro, lập kế hoạch, giám sát và quản lý phiếu bảo trì.

> **Phạm vi sử dụng:** Đây là sản phẩm học tập/nghiên cứu. Ứng dụng hiện nhận dữ liệu bằng cách nhập thủ công hoặc tải CSV, chưa kết nối cảm biến, PLC hay IoT thời gian thực. Kết quả dự đoán và xếp hạng chỉ có giá trị hỗ trợ tham khảo, không thay thế kiểm tra kỹ thuật hoặc quyết định của nhân viên bảo trì. Mức ảnh hưởng, chi phí, thời lượng và hiệu quả bảo trì trong kịch bản lập kế hoạch là tham số giả định do người dùng cấu hình, không phải số liệu vận hành hay khoản tiết kiệm đã được đo lường.

## 1. Mục tiêu và quy trình hoạt động

**Mục tiêu chính:** Xây dựng hệ thống hỗ trợ lập kế hoạch bảo trì máy móc dựa trên đánh giá rủi ro bằng học máy.

Các mục tiêu thành phần:
- So sánh và lựa chọn mô hình phân loại nguy cơ hỏng.
- Giải thích đóng góp của các đặc trưng vào đầu ra mô hình bằng SHAP.
- Kết hợp xác suất hỏng với mức ảnh hưởng ước tính để xếp hạng rủi ro.
- Tối ưu lựa chọn công việc bảo trì theo ngân sách và tổng giờ nhân công.
- Tích hợp các chức năng vào ứng dụng quản lý thiết bị, lịch sử dự đoán và phiếu bảo trì.

Quy trình chính:
1. **Tiếp nhận dữ liệu:** Người dùng chọn thiết bị và nhập sáu thông số vận hành, hoặc tải tệp CSV cho dự đoán hàng loạt.
2. **Kiểm tra và tiền xử lý:** Kiểm tra cột, kiểu dữ liệu, giá trị thiếu, loại máy và miền giá trị; sau đó áp dụng pipeline tiền xử lý đã huấn luyện.
3. **Dự đoán:** Mô hình XGBoost ước lượng xác suất hỏng \(P(\text{failure})\).
4. **Phân loại:** So sánh xác suất với threshold 0,38 để tạo nhãn bình thường/nguy cơ hỏng.
5. **Giải thích:** SHAP cung cấp thông tin về đóng góp của từng đặc trưng vào đầu ra mô hình.
6. **Đánh giá rủi ro:** Tính Expected Loss bằng xác suất hỏng nhân với mức thiệt hại ước tính do người dùng khai báo.
7. **Lập kế hoạch:** Bộ tối ưu MILP lựa chọn tập công việc có lợi ích ước tính lớn nhất trong giới hạn ngân sách và nhân công; ứng dụng có các phương án tham chiếu dạng greedy.
8. **Theo dõi:** Lưu lịch sử, tạo phiếu bảo trì và cập nhật trạng thái chờ xử lý, đang thực hiện, đã hoàn thành.

Threshold chỉ phục vụ phân loại nhãn. Expected Loss sử dụng xác suất liên tục, không sử dụng nhãn 0/1.

## 2. Dữ liệu và đặc trưng

Dự án sử dụng **AI4I 2020 Predictive Maintenance Dataset** từ UCI Machine Learning Repository:

- Nguồn: https://archive.ics.uci.edu/dataset/601/ai4i
- Quy mô: 10.000 bản ghi.
- Bình thường: 9.661 mẫu (96,61%).
- Hỏng: 339 mẫu (3,39%).
- Nhãn mục tiêu: `Machine failure`.

Sáu đặc trưng đầu vào:
| Đặc trưng | Ý nghĩa |
|---|---|
| `Type` | Loại máy/sản phẩm: L, M, H |
| `Air temperature [K]` | Nhiệt độ không khí |
| `Process temperature [K]` | Nhiệt độ quy trình |
| `Rotational speed [rpm]` | Tốc độ quay |
| `Torque [Nm]` | Mô-men xoắn |
| `Tool wear [min]` | Độ mài mòn dụng cụ |

Các trường định danh `UDI`, `Product ID` và các cột mô tả trực tiếp dạng lỗi `TWF`, `HDF`, `PWF`, `OSF`, `RNF` được loại khỏi tập đặc trưng nhằm hạn chế rò rỉ thông tin mục tiêu.

AI4I 2020 là bộ dữ liệu tổng hợp phục vụ nghiên cứu và thực hành, không phải dữ liệu cảm biến thu thập trực tiếp từ một dây chuyền sản xuất cụ thể.

## 3. Phương pháp học máy

### 3.1. Tiền xử lý và thiết kế thực nghiệm

- Chia dữ liệu theo tỷ lệ train/test = 80/20, phân tầng theo nhãn, `random_state=42`.
- Đặc trưng số: điền giá trị thiếu bằng trung vị và chuẩn hóa bằng `StandardScaler`.
- Đặc trưng phân loại: điền giá trị thiếu bằng giá trị xuất hiện phổ biến và mã hóa `OneHotEncoder`.
- Các bước tiền xử lý được đặt trong pipeline để được fit bên trong từng fold, hạn chế rò rỉ dữ liệu.
- So sánh mô hình bằng `Stratified 5-Fold Cross-Validation` trên tập huấn luyện.
- F1-score trung bình là tiêu chí chính để lựa chọn mô hình; PR-AUC được dùng bổ sung do dữ liệu mất cân bằng.

### 3.2. Bảy thuật toán được so sánh

1. Logistic Regression
2. K-Nearest Neighbors (KNN)
3. Decision Tree
4. Random Forest
5. Support Vector Machine (SVM)
6. Gradient Boosting
7. XGBoost

### 3.3. Kết quả Cross-Validation

| Mô hình | CV F1 mean ± SD | Precision | Recall | PR-AUC |
|---|---:|---:|---:|---:|
| XGBoost | **0,7126 ± 0,0176** | 0,8336 | 0,6276 | 0,7806 |
| Gradient Boosting | 0,7090 ± 0,0371 | 0,8725 | 0,6017 | **0,7839** |
| Random Forest | 0,6256 ± 0,0376 | 0,6004 | 0,6533 | 0,6907 |
| Decision Tree | 0,4791 ± 0,0388 | 0,3632 | 0,7161 | 0,5783 |
| KNN | 0,4742 ± 0,0281 | 0,7904 | 0,3396 | 0,5389 |
| SVM | 0,4210 ± 0,0228 | 0,2783 | 0,8670 | 0,6607 |
| Logistic Regression | 0,2346 ± 0,0100 | 0,1374 | 0,8044 | 0,4409 |

XGBoost được lựa chọn vì có F1 trung bình cao nhất. Gradient Boosting có PR-AUC trung bình cao hơn một chút; vì vậy XGBoost không được xem là tốt nhất trên mọi chỉ số. Độ lệch chuẩn F1 của XGBoost trong năm fold là 0,0176.

### 3.4. Lựa chọn threshold và đánh giá kiểm thử

Threshold được lựa chọn bằng các xác suất Out-of-Fold (OOF) trên tập huấn luyện. Các mức từ 0,10 đến 0,90 với bước 0,01 được khảo sát; threshold 0,38 có F1 tốt nhất trên dự đoán OOF trong thực nghiệm được báo cáo.

Kết quả XGBoost trên tập kiểm thử tại threshold 0,38:

| Chỉ số | Kết quả |
|---|---:|
| Accuracy | 0,9860 |
| Precision | 0,8333 |
| Recall | 0,7353 |
| F1-score | 0,7813 |

Ma trận nhầm lẫn:
- True Negative (TN): 1.922
- False Positive (FP): 10
- False Negative (FN): 18
- True Positive (TP): 50

Tập kiểm thử đã được xem xét trong quá trình phát triển và thử nghiệm trước đó; không nên xem đây là tập holdout độc lập hoàn toàn chưa từng được quan sát. Kết quả cần được xác nhận thêm bằng dữ liệu độc lập khi có điều kiện.

## 4. Giải thích mô hình bằng SHAP

SHAP (SHapley Additive exPlanations) phân rã đầu ra mô hình thành giá trị nền và đóng góp của từng đặc trưng. Trong hệ thống:
- Giải thích toàn cục giúp quan sát mức độ đóng góp của các đặc trưng trên tập mẫu.
- Giải thích cục bộ giúp xem đặc trưng nào đẩy đầu ra mô hình theo chiều tăng hoặc giảm đối với một dự đoán cụ thể.
- Với XGBoost trong báo cáo, SHAP giải thích `raw margin` (log-odds), không phải phần trăm xác suất trực tiếp.

Giá trị SHAP mô tả hành vi của mô hình trên dữ liệu được phân tích; không chứng minh quan hệ nhân quả và không xác định chắc chắn nguyên nhân vật lý gây hỏng.

## 5. Đánh giá rủi ro và tối ưu kế hoạch bảo trì

### 5.1. Expected Loss

Với thiết bị \(i\):

\[
EL_i = p_i \times I_i
\]

Trong đó:
- \(p_i\): xác suất hỏng do XGBoost ước lượng.
- \(I_i\): mức thiệt hại ước tính nếu thiết bị hỏng, do người quản lý khai báo.

Thiết bị được xếp hạng theo Expected Loss giảm dần. Đây là chỉ báo xếp hạng theo kịch bản, không phải tổn thất tài chính đã quan sát và cũng không phải một xác suất mới.

### 5.2. Tối ưu lựa chọn công việc bằng MILP

Với mỗi công việc \(i\), người dùng khai báo chi phí \(c_i\), số giờ nhân công \(h_i\) và hiệu quả giả định \(e_i\). Lợi ích ước tính:

\[
B_i = p_i \times I_i \times e_i
\]

Biến quyết định nhị phân \(x_i\) bằng 1 nếu chọn công việc và bằng 0 nếu không chọn:

\[
\max \sum_i B_i x_i
\]

với các ràng buộc:

\[
\sum_i c_i x_i \le C, \qquad
\sum_i h_i x_i \le H, \qquad
x_i \in \{0,1\}
\]

Trong đó \(C\) là ngân sách tối đa và \(H\) là tổng giờ nhân công khả dụng. Bộ giải MILP của SciPy tối đa hóa tổng lợi ích ước tính trong hai giới hạn. Đây là thành phần tối ưu hóa vận trù học, không phải thuật toán học máy. Hệ thống cũng cung cấp phương án tham chiếu greedy theo Expected Loss và theo tỷ lệ lợi ích/chi phí.

### 5.3. Kịch bản minh họa trong báo cáo

Kịch bản kiểm thử sử dụng ba thiết bị:
- MACHINE-001: mức thiệt hại giả định 5.000.000 VND; xác suất hỏng khoảng 0,06%; Expected Loss khoảng 2.967 VND.
- MACHINE-002: mức thiệt hại giả định 10.000.000 VND; xác suất hỏng khoảng 7,28%; Expected Loss khoảng 727.951 VND.
- MACHINE-003: mức thiệt hại giả định 3.000.000 VND; xác suất hỏng khoảng 0,06%; Expected Loss khoảng 1.798 VND.

MACHINE-002 được xếp ưu tiên cao nhất trong kịch bản này.

Giới hạn lập kế hoạch: ngân sách 10.000.000 VND và 16 giờ nhân công. Mỗi công việc được cấu hình chi phí giả định 1.000.000 VND, thời lượng 4 giờ và hiệu quả giả định 0,80. Bộ tối ưu chọn cả ba công việc, sử dụng 3.000.000 VND và 12 giờ.

Các con số trên là kịch bản minh họa với tham số giả định, không phải chi phí, hiệu quả hoặc khoản tiết kiệm đã được đo tại nhà máy.

## 6. Kiến trúc và chức năng phần mềm

Ứng dụng được tổ chức theo cấu trúc Streamlit – các mô-đun xử lý – SQLite.

### Thành phần chính được mô tả trong báo cáo và slide

- Giao diện: `app.py` và các trang `pages/1–6`.
- Suy luận: `src/inference.py` và mô hình XGBoost đã huấn luyện.
- Đánh giá rủi ro: `src/risk_assessment.py`.
- Tối ưu: `src/optimization.py`, sử dụng MILP.
- Lưu trữ: SQLite.

### Các nhóm chức năng

- Dashboard và quản lý thiết bị.
- Dự đoán một thiết bị hoặc dự đoán hàng loạt từ CSV.
- Giải thích dự đoán bằng SHAP.
- Đánh giá và xếp hạng rủi ro theo Expected Loss.
- Lập kế hoạch theo ngân sách và giờ nhân công.
- Giám sát lịch sử dự đoán.
- Tạo phiếu bảo trì và cập nhật trạng thái `pending`, `in_progress`, `completed`.

### Các bảng SQLite chính

| Bảng | Vai trò |
|---|---|
| `machines` | Danh mục thiết bị |
| `prediction_history` | Thông số đầu vào, xác suất, nhãn, threshold, mô hình, nguồn và thời điểm |
| `machine_risk_profiles` | Mức độ quan trọng, thiệt hại ước tính và đơn vị tiền tệ |
| `maintenance_records` | Nội dung công việc, mức ưu tiên, trạng thái và thời điểm hoàn thành |

Một dự đoán có thể liên kết với thiết bị qua mã định danh nội bộ. Dự đoán thử nghiệm không gắn thiết bị có thể có `machine_id` rỗng.

Việc đánh dấu phiếu bảo trì hoàn thành không tự động thay đổi thông số vận hành hoặc xác suất dự đoán. Khi đánh giá lại, người dùng nhập bộ thông số mới và chạy dự đoán mới. So sánh trước/sau chỉ là so sánh đầu ra mô hình từ hai bộ đầu vào khác nhau, không chứng minh bảo trì gây ra sự thay đổi xác suất.

## 7. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | Python |
| Xử lý dữ liệu | Pandas, NumPy |
| Học máy | Scikit-learn, XGBoost |
| Giải thích mô hình | SHAP |
| Tối ưu hóa | SciPy (MILP) |
| Giao diện | Streamlit |
| Cơ sở dữ liệu | SQLite |
| Trực quan hóa | Matplotlib, Seaborn |
| Lưu/nạp mô hình | Joblib |

## 8. Cài đặt và chạy ứng dụng trên Windows

Khuyến nghị sử dụng Python 3.11.x. Mở PowerShell tại thư mục gốc dự án.

Tạo và kích hoạt môi trường ảo:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Cài đặt thư viện:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Khởi chạy Streamlit:

```powershell
python -m streamlit run app.py
```

Mở địa chỉ local được Streamlit hiển thị trong terminal, thường là:

```text
http://localhost:8501
```

Nếu PowerShell chặn kích hoạt môi trường ảo trong phiên hiện tại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 9. Kiểm thử và giới hạn

Báo cáo mô tả kiểm thử luồng nghiệp vụ trên ba thiết bị mẫu: đăng ký thiết bị, dự đoán, lưu lịch sử, tính Expected Loss, tối ưu kế hoạch, tạo phiếu và cập nhật trạng thái, sau đó nhập thông số mới để đánh giá lại. Đây là kiểm thử chức năng trong kịch bản minh họa, không phải đánh giá triển khai công nghiệp hay kiểm định an toàn.

Các giới hạn chính:
- AI4I 2020 là dữ liệu tổng hợp, chưa đại diện cho mọi môi trường sản xuất.
- Chưa kết nối cảm biến, PLC hoặc IoT và chưa nhận dữ liệu thời gian thực.
- Mô hình phân loại nguy cơ tại thời điểm nhận đầu vào, không dự báo Remaining Useful Life (RUL).
- Xác suất đầu ra chưa được xác nhận là đã hiệu chuẩn.
- SHAP không chứng minh quan hệ nhân quả.
- Expected Loss phụ thuộc mức thiệt hại do người dùng khai báo.
- Lợi ích tối ưu phụ thuộc chi phí, thời lượng và hiệu quả giả định.
- SQLite trong nguyên mẫu là lưu trữ cục bộ; chưa triển khai đồng bộ nhiều người dùng, phân quyền hoặc sao lưu tự động ở cấp sản xuất.

## 10. Hướng phát triển

- Thu thập dữ liệu vận hành thực tế có dấu thời gian và lịch sử bảo trì.
- Đánh giá mô hình trên nhiều dòng máy và điều kiện vận hành.
- Hiệu chuẩn xác suất và lựa chọn threshold theo chi phí bỏ sót/cảnh báo nhầm.
- Nghiên cứu dự báo Remaining Useful Life (RUL).
- Đánh giá hiệu quả kế hoạch bằng dữ liệu chi phí và kết quả bảo trì thực.
- Bổ sung các cơ chế triển khai an toàn, phân quyền và sao lưu dữ liệu.

## 11. Tài liệu tham khảo

1. UCI Machine Learning Repository, “AI4I 2020 Predictive Maintenance Dataset,” 2020. https://archive.ics.uci.edu/dataset/601/ai4i
2. L. Breiman, “Random Forests,” *Machine Learning*, vol. 45, pp. 5–32, 2001.
3. T. Chen and C. Guestrin, “XGBoost: A Scalable Tree Boosting System,” *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, 2016.
4. J. H. Friedman, “Greedy Function Approximation: A Gradient Boosting Machine,” *The Annals of Statistics*, 2001.

---

**Ghi chú:** README này được đồng bộ theo nội dung báo cáo PDF và slide báo cáo được cung cấp. Tên module và cấu trúc thư mục cần được giữ khớp với mã nguồn thực tế trong repository khi cập nhật.
