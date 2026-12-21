# Nhật ký thay đổi

## 1.0.0 (21/12/2026)

Bản nộp cuối kỳ.

### Phân hệ thuật toán và đánh giá
- K-Means tự cài đặt theo Lloyd, ba cách khởi tạo tâm (Random, K-Means++, Maximin) theo mẫu Strategy.
- `n_init` chạy nhiều lần khởi tạo độc lập, giữ lần có WCSS nhỏ nhất.
- Observer phát trạng thái từng vòng để giao diện xem lại quá trình hội tụ.
- WCSS, Silhouette, Elbow (chuẩn hóa hai trục, ngưỡng 0,1), so sánh thực nghiệm theo một tham số.
- Silhouette tính theo từng khối, bộ nhớ tạm tăng tuyến tính theo số điểm; có thể ước lượng trên mẫu ngẫu nhiên (`silhouette_sample_size`).
- Bảng số liệu của Elbow và của so sánh thực nghiệm (`to_rows()`), xuất được ra CSV.

### Phân hệ dữ liệu và giao diện
- Đọc CSV, TSV, JSON theo mẫu Factory Method; chọn đặc trưng, xử lý ô thiếu, bỏ dòng trùng, chuẩn hóa Z-score, Min-Max, Robust.
- Sửa bảng dữ liệu với Undo/Redo theo mẫu Command; dữ liệu đổi thì kết quả hiện tại hết hiệu lực.
- Xuất kết quả một lần chạy ra CSV hoặc JSON theo mã lần chạy.
- Giao diện PySide6: bảng dữ liệu, biểu đồ hội tụ, Elbow, bảng chỉ số; chạy K-Means ở luồng nền.

### Đóng gói và công cụ
- `clusterlab.spec` đóng gói một tệp `ClusterLab.exe`; `scripts/build_exe.bat` build trên Windows.
- Workflow build Windows (kiểm thử, đóng gói, chạy thử exe) và workflow kiểm thử trên Linux.
- `scripts/compare_init.py` tái lập thí nghiệm so sánh khởi tạo, `scripts/benchmark.py` đo thời gian.
