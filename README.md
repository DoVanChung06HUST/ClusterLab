# ClusterLab

Hệ thống phân cụm và trực quan hóa dữ liệu sử dụng K-Means (BTL Lập trình hướng đối tượng, MI4090).

## Trạng thái hiện tại

**Lõi phân cụm (phần Chung), chạy độc lập với giao diện:**

- `shared/models`: `KMeansConfig`, `IterationSnapshot`, `ClusteringResult` (kèm `Centroid`, `Cluster`, `ClusterAssignment`, `StopReason`), `EvaluationResult`, `ElbowPoint`, `ElbowResult`, `ExperimentResult`.
- `shared/interfaces`: `CentroidInitializer` (Strategy), `IterationObserver` (Observer).
- `business/clustering`: `KMeansEngine` (Lloyd, NumPy), `RandomInitializer`, `KMeansPlusPlusInitializer`, xử lý cụm rỗng, điều kiện dừng.
- `business/evaluation`: `ClusterEvaluator` (WCSS, Silhouette, N/A theo BR15), `ElbowAnalyzer`, `ExperimentRunner` (UC12).
- `business/controllers/clustering_controller.py`: `ClusteringController` với `configure`, `run`, `get_iteration`, `suggest_k`, `evaluate`, `compare`.

**Bản demo, Duy sẽ thay hoặc hoàn thiện:**

- `data_access/readers/csv_reader.py`: chỉ đọc CSV (chưa có JSON, Factory Method).
- `business/preprocessing/data_preprocessor.py`: chọn đặc trưng, loại dòng thiếu, chuẩn hóa Z-score/Min-Max.
- `business/controllers/data_controller.py`: chưa có chỉnh sửa, Undo/Redo (Command), xuất kết quả.
- `presentation/`: GUI PySide6 + Matplotlib. GUI chỉ gọi controller, các tác vụ chạy K-Means, Elbow, so sánh chạy ở luồng nền (`QThreadPool`).
- `PreparedDataset` và `shared/exceptions/clustering_errors.py` cần thống nhất lại khi tích hợp.

## Cài đặt và chạy

```bash
pip install -r requirements.txt
pip install -e .                     # cài package clusterlab ở chế độ editable
python -m pytest                     # chạy kiểm thử
python scripts/demo_core.py          # demo lõi trên terminal
python -m clusterlab.main            # mở GUI demo
python -m clusterlab.main datasets/khach_hang.csv   # mở GUI và nạp sẵn file
```

Luồng trên GUI: Mở file CSV → chọn đặc trưng, chuẩn hóa → Áp dụng tiền xử lý → cấu hình K-Means → Chạy K-Means (tab Hội tụ, kéo thanh trượt hoặc bấm Phát để xem từng vòng) → Khảo sát Elbow → So sánh thực nghiệm (tab Chỉ số).

Chụp lại màn hình từ một lần chạy thật trên dữ liệu mẫu (không cần màn hình):

```bash
QT_QPA_PLATFORM=offscreen python scripts/capture_screenshots.py docs/screenshots
```

Trên Windows bỏ phần `QT_QPA_PLATFORM=offscreen`.

## Dữ liệu mẫu

Cả hai file trong `datasets/` là dữ liệu tổng hợp, sinh bằng `scripts/make_datasets.py` với seed cố định:

- `ba_cum.csv`: 180 điểm 2 chiều quanh 3 tâm.
- `khach_hang.csv`: 200 khách hàng giả lập (tuổi, thu nhập, điểm chi tiêu, khu vực) quanh 4 nhóm, có 3 giá trị thiếu.

## Một số quy ước trong mã

- Nhãn công khai (snapshot, kết quả, đánh giá) là 1..K. Các phương thức tính toán của `KMeansEngine` dùng chỉ số nội bộ 0..K-1.
- `history[0]` là trạng thái ngay sau khởi tạo tâm; mỗi snapshot chứa nhãn, tâm và WCSS của cùng một trạng thái.
- Hòa khoảng cách thì gán về tâm có chỉ số nhỏ hơn (BR12).
- Cụm rỗng: lấy điểm xa tâm của nó nhất (từ cụm còn hơn một điểm) làm tâm mới; không làm được thì ném `EmptyClusterError` (BR14).
- Dừng khi nhãn không đổi, hoặc dịch chuyển tâm lớn nhất ≤ `tolerance`, hoặc đạt `max_iter` (trường hợp cuối `converged = False`).
- Elbow: chuẩn hóa đường cong về [0, 1], chọn K xa đoạn thẳng nối hai đầu nhất; khoảng cách nhỏ hơn `min_gap` (mặc định 0.1) thì không gợi ý.
- Mỗi lần chạy chỉ khởi tạo một lần (chưa có `n_init`), nên với một số seed K-Means có thể dừng ở cực tiểu địa phương. Ví dụ trên `khach_hang.csv`, K = 4, seed 0 và 1 cho WCSS ≈ 146, seed 2–4 cho WCSS ≈ 30.8.
