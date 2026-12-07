# ClusterLab

Hệ thống phân cụm và trực quan hóa dữ liệu sử dụng K-Means, bài tập lớn học phần Lập trình hướng đối tượng (MI4090), nhóm Đỗ Văn Chung – Hoàng Đình Duy.

## Chức năng

- Nhập dữ liệu CSV, TSV, JSON (mảng bản ghi); xem và chỉnh sửa bảng, thêm/xóa dòng, Hoàn tác/Làm lại.
- Làm sạch: phát hiện ô thiếu/không hợp lệ, bỏ dòng hoặc điền trung bình/trung vị, bỏ dòng trùng.
- Chọn đặc trưng, chuẩn hóa Z-score, Min-Max, Robust hoặc giữ nguyên.
- K-Means tự cài bằng NumPy với ba cách khởi tạo: ngẫu nhiên, K-Means++, Maximin.
- Xem từng vòng hội tụ, gợi ý số cụm bằng Elbow, đánh giá WCSS và Silhouette, so sánh nhiều lần chạy.
- Xuất kết quả ra CSV (nhãn từng dòng, giá trị gốc) và JSON (cấu hình, chỉ số, tâm cụm ở thang gốc, lịch sử WCSS).

## Cài đặt

Yêu cầu Python 3.10 trở lên (đã chạy với 3.13).

```bash
pip install -r requirements.txt
pip install -e .
```

## Chạy

```bash
python -m clusterlab.main                           # mở GUI
python -m clusterlab.main datasets/khach_hang.csv   # mở GUI và nạp sẵn file
python scripts/demo_core.py                         # demo lõi K-Means trên terminal
python -m pytest                                    # chạy toàn bộ kiểm thử
```

Kịch bản demo trên GUI: mở `datasets/khach_hang.csv` → giữ 3 cột số, “Bỏ dòng”, Z-score → Áp dụng tiền xử lý → Khảo sát Elbow (K gợi ý) → đặt K, Chạy K-Means → kéo thanh trượt hoặc bấm Phát ở tab Hội tụ → tab Chỉ số xem WCSS, Silhouette, tâm cụm → So sánh init_method → sửa một ô ở tab Dữ liệu để thấy kết quả cũ hết hiệu lực, bấm Hoàn tác → Xuất CSV/JSON.

## Đóng gói thành một file thực thi

```bash
pip install pyinstaller
pyinstaller clusterlab.spec
```

File chạy nằm ở `dist/ClusterLab` (Windows: `dist/ClusterLab.exe`). `configs/` và `datasets/` được nhúng vào gói và tìm theo đường dẫn tương đối (`shared/paths.py`), nên chạy được khi chép sang máy khác. Cần build trên đúng hệ điều hành sẽ chạy.

## Cấu trúc

```text
src/clusterlab/
├── main.py                  # đọc cấu hình, lắp các lớp, mở cửa sổ
├── presentation/            # PySide6 + Matplotlib, worker luồng nền
├── business/
│   ├── controllers/         # DataController (UC01–06), ClusteringController (UC07–12)
│   ├── clustering/          # KMeansEngine, khởi tạo (Strategy), điều kiện dừng
│   ├── evaluation/          # ClusterEvaluator, ElbowAnalyzer, ExperimentRunner
│   └── preprocessing/       # làm sạch, chọn đặc trưng, Scaler, commands/ (Command)
├── data_access/             # readers/ (Factory Method), exporters/, repositories/, config_loader
└── shared/                  # models/, interfaces/, exceptions/, paths.py
configs/app_config.json      # giá trị mặc định của GUI
datasets/                    # dữ liệu mẫu
tests/                       # test_clustering/, test_data/, test_integration/
docs/doi_chieu_uc_br.md      # đối chiếu UC, BR, pattern với code
```

Kiến trúc ba tầng: `presentation` chỉ gọi `business.controllers`; `business` không phụ thuộc PySide6; `data_access` không chứa logic phân cụm; `shared` không phụ thuộc tầng nào.

## Dữ liệu mẫu

Hai file trong `datasets/` là dữ liệu tổng hợp, sinh bằng `scripts/make_datasets.py` với seed cố định:

- `ba_cum.csv`: 180 điểm 2 chiều quanh 3 tâm, có cột `id`.
- `khach_hang.csv`: 200 khách hàng giả lập (tuổi, thu nhập, điểm chi tiêu, khu vực) quanh 4 nhóm, có 3 ô thiếu.

## Quy ước trong mã

- Nhãn công khai là 1..K; các phương thức tính toán của `KMeansEngine` dùng chỉ số 0..K-1.
- ID dòng (`row_id`) gắn cố định với bản ghi từ lúc nhập, không đổi khi thêm/xóa dòng khác.
- `history[0]` là trạng thái ngay sau khởi tạo; mỗi snapshot chứa nhãn, tâm, WCSS của cùng một trạng thái.
- Hòa khoảng cách gán về tâm có chỉ số nhỏ hơn; cụm rỗng nhận điểm xa tâm nhất từ cụm còn hơn một điểm.
- Dừng khi nhãn không đổi, dịch chuyển tâm ≤ tolerance, hoặc đạt max_iter (khi đó `converged = False`).
- Cột số được nhận diện khi ít nhất 80% ô khác rỗng là số; ô còn lại bị đánh dấu không hợp lệ (tô vàng trên bảng).
- `n_init` (mặc định 1): chạy n lần khởi tạo, giữ lần có WCSS nhỏ nhất. Lần đầu dùng đúng seed gốc, các lần sau dùng seed con sinh từ `SeedSequence(seed)` nên vẫn tái lập được. Ví dụ `khach_hang.csv`, K = 4, Random, seed 50: n_init = 1 cho WCSS ≈ 147.8 (cực tiểu địa phương), n_init = 10 cho WCSS ≈ 30.8.
- Lỗi nghiệp vụ đều kế thừa `ClusterLabError`; GUI bắt một chỗ (`MainWindow._guard`) để hiển thị thống nhất.
