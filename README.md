# ClusterLab

Bài tập lớn học phần Lập trình hướng đối tượng (MI4090): ứng dụng desktop phân cụm dữ liệu bằng K-Means, có trực quan hóa quá trình hội tụ, khảo sát Elbow và so sánh thực nghiệm.

Nhóm: Đỗ Văn Chung, Hoàng Đình Duy.

## Chạy bản đóng gói (Windows)

Tải `ClusterLab.exe` ở mục Releases (hoặc ở artifact `ClusterLab-windows` của workflow *Build Windows*), rồi mở trực tiếp. Không cần cài Python. Hai bộ dữ liệu mẫu `ba_cum.csv` và `khach_hang.csv` có sẵn trong hộp thoại mở tệp.

## Chạy từ mã nguồn

Python 3.10 trở lên.

```bash
pip install -r requirements.txt
pip install -e .
python -m clusterlab.main                          # mở giao diện
python -m clusterlab.main datasets/khach_hang.csv  # mở kèm tệp dữ liệu
python scripts/demo_core.py                        # demo lõi K-Means trên terminal
python scripts/compare_init.py                      # tái lập bảng so sánh ba cách khởi tạo
python scripts/benchmark.py                         # đo thời gian phân cụm và Silhouette
```

## Kiểm thử

```bash
python -m pytest
```

Ca kiểm thử giao diện cần màn hình; trên máy không có màn hình (CI, Linux server) đặt `QT_QPA_PLATFORM=offscreen`.

## Đóng gói

Trên Windows:

```bat
scripts\build_exe.bat
```

Script cài thư viện, chạy toàn bộ kiểm thử rồi gọi `pyinstaller clusterlab.spec`. Kết quả là một tệp `dist\ClusterLab.exe`; `configs/` và `datasets/` được nhúng vào trong tệp, `shared/paths.py` tìm chúng qua `sys._MEIPASS`.

Workflow `.github/workflows/build-windows.yml` làm đúng các bước trên trên máy Windows của GitHub mỗi lần push lên `main`, chạy thử `ClusterLab.exe` 20 giây và lưu tệp exe làm artifact. Push tag `v*` (ví dụ `v1.0.0`) thì tệp exe được đính kèm vào Release.

Workflow `.github/workflows/tests.yml` chạy bộ kiểm thử trên Ubuntu với Python 3.10 và 3.13 cho mọi lần push và pull request.

## Cấu hình

Giá trị mặc định của giao diện nằm trong `configs/app_config.json` (K, phương pháp khởi tạo, `max_iter`, `tolerance`, seed, `n_init`, khoảng K cho Elbow, chuẩn hóa, cách xử lý giá trị thiếu). `silhouette_sample_size` bằng 0 thì Silhouette tính trên toàn bộ điểm; đặt một số dương (ví dụ 2000) để ước lượng trên mẫu ngẫu nhiên khi dữ liệu lớn. Tệp sai định dạng thì ứng dụng báo và dùng giá trị mặc định.

## Cấu trúc

```text
src/clusterlab/
├── main.py              # lắp ráp đối tượng, mở cửa sổ chính
├── presentation/        # MainWindow, các panel, biểu đồ, luồng nền
├── business/
│   ├── controllers/     # DataController, ClusteringController
│   ├── clustering/      # KMeansEngine, khởi tạo tâm (Random, K-Means++, Maximin), điều kiện dừng
│   ├── evaluation/      # ClusterEvaluator (WCSS, Silhouette), ElbowAnalyzer, ExperimentRunner
│   └── preprocessing/   # chọn đặc trưng, làm sạch, chuẩn hóa, lệnh Undo/Redo
├── data_access/         # đọc CSV/TSV/JSON, xuất CSV/JSON, kho kết quả, đọc cấu hình
└── shared/              # models/, interfaces/, exceptions/, paths.py
tests/                   # test_clustering/, test_data/, test_integration/
configs/app_config.json
datasets/                # ba_cum.csv, khach_hang.csv
scripts/                 # demo_core.py, compare_init.py, benchmark.py, make_datasets.py, build_exe.bat
docs/                    # huong_dan_su_dung.md
CHANGELOG.md             # lịch sử thay đổi
clusterlab.spec          # cấu hình PyInstaller
run_clusterlab.py        # điểm vào khi đóng gói
```

## Quy ước

- Nhãn công khai là 1..K, các phương thức tính toán của `KMeansEngine` dùng chỉ số 0..K-1.
- `history[0]` là trạng thái ngay sau khởi tạo.
- Hòa khoảng cách thì gán về tâm có chỉ số nhỏ hơn; cụm rỗng nhận điểm xa tâm nhất từ cụm còn hơn một điểm.
- Dừng khi nhãn không đổi, dịch chuyển tâm ≤ tolerance, hoặc đạt max_iter (khi đó `converged = False`).
- `n_init` (mặc định 1): chạy n lần khởi tạo, giữ lần có WCSS nhỏ nhất. Lần đầu dùng đúng seed, các lần sau dùng seed con từ `SeedSequence(seed)`.
