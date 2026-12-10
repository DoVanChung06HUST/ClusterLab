# ClusterLab

Bài tập lớn học phần Lập trình hướng đối tượng (MI4090): phân cụm dữ liệu bằng K-Means.

Nhóm: Đỗ Văn Chung, Hoàng Đình Duy.

## Cài đặt

Python 3.10 trở lên.

```bash
pip install -r requirements.txt
pip install -e .
```

## Chạy

```bash
python scripts/demo_core.py   # demo lõi K-Means trên terminal
python -m pytest              # chạy kiểm thử
```

## Cấu trúc

```text
src/clusterlab/
├── business/
│   ├── clustering/      # KMeansEngine, khởi tạo tâm (Random, K-Means++, Maximin), điều kiện dừng
│   ├── evaluation/      # ClusterEvaluator (WCSS, Silhouette), ElbowAnalyzer, ExperimentRunner
│   └── controllers/     # ClusteringController
└── shared/              # models/, interfaces/, exceptions/
tests/test_clustering/   # kiểm thử phần phân cụm
scripts/demo_core.py
```

## Quy ước

- Nhãn công khai là 1..K, các phương thức tính toán của `KMeansEngine` dùng chỉ số 0..K-1.
- `history[0]` là trạng thái ngay sau khởi tạo.
- Hòa khoảng cách thì gán về tâm có chỉ số nhỏ hơn; cụm rỗng nhận điểm xa tâm nhất từ cụm còn hơn một điểm.
- Dừng khi nhãn không đổi, dịch chuyển tâm ≤ tolerance, hoặc đạt max_iter (khi đó `converged = False`).
- `n_init` (mặc định 1): chạy n lần khởi tạo, giữ lần có WCSS nhỏ nhất. Lần đầu dùng đúng seed, các lần sau dùng seed con từ `SeedSequence(seed)`.
