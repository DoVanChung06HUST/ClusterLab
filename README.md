# ClusterLab

Hệ thống phân cụm và trực quan hóa dữ liệu sử dụng K-Means (BTL Lập trình hướng đối tượng, MI4090).

## Trạng thái hiện tại

Đã có lõi phân cụm, chạy độc lập với giao diện:

- `shared/models`: `KMeansConfig`, `IterationSnapshot`, `ClusteringResult` (kèm `Centroid`, `Cluster`, `ClusterAssignment`, `StopReason`), `EvaluationResult`, `ElbowPoint`, `ElbowResult`. `PreparedDataset` là bản tối thiểu để chạy lõi, sẽ thống nhất lại với phân hệ dữ liệu.
- `shared/interfaces`: `CentroidInitializer` (Strategy), `IterationObserver` (Observer).
- `business/clustering`: `KMeansEngine` (Lloyd, NumPy), `RandomInitializer`, `KMeansPlusPlusInitializer`, xử lý cụm rỗng, điều kiện dừng.
- `business/evaluation`: `ClusterEvaluator` (WCSS, Silhouette, N/A theo BR15), `ElbowAnalyzer`.

Chưa có: GUI, đọc CSV/JSON, tiền xử lý, Command, Factory Method, `ClusteringController`, `ExperimentRunner`.

## Cài đặt và chạy

```bash
pip install -r requirements.txt
pip install -e .            # cài package clusterlab ở chế độ editable
python -m pytest            # chạy kiểm thử
python scripts/demo_core.py # demo lõi trên terminal
```

## Một số quy ước trong mã

- Nhãn công khai (snapshot, kết quả, đánh giá) là 1..K. Các phương thức tính toán của `KMeansEngine` dùng chỉ số nội bộ 0..K-1.
- `history[0]` là trạng thái ngay sau khởi tạo tâm; mỗi snapshot chứa nhãn, tâm và WCSS của cùng một trạng thái.
- Hòa khoảng cách thì gán về tâm có chỉ số nhỏ hơn (BR12).
- Cụm rỗng: lấy điểm xa tâm của nó nhất (từ cụm còn hơn một điểm) làm tâm mới; không làm được thì ném `EmptyClusterError` (BR14).
- Dừng khi nhãn không đổi, hoặc dịch chuyển tâm lớn nhất ≤ `tolerance`, hoặc đạt `max_iter` (trường hợp cuối `converged = False`).
- Elbow: chuẩn hóa đường cong về [0, 1], chọn K xa đoạn thẳng nối hai đầu nhất; khoảng cách nhỏ hơn `min_gap` (mặc định 0.1) thì không gợi ý.
