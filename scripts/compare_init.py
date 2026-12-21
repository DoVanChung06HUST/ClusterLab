"""Tái lập thí nghiệm so sánh ba cách khởi tạo tâm trên dữ liệu khách hàng.

Quy trình giống khi thao tác trên giao diện: nhập datasets/khach_hang.csv, chọn
tuổi, thu nhập, điểm chi tiêu, bỏ dòng thiếu, chuẩn hóa Z-score, K = 4, seed 50.
In WCSS, Silhouette và số vòng của từng cách khởi tạo với n_init = 1 và 10.

    python scripts/compare_init.py
    python scripts/compare_init.py --k 3 --seed 0 --csv ket_qua.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clusterlab.business.controllers import create_clustering_controller, create_data_controller  # noqa: E402
from clusterlab.data_access.repositories import InMemoryResultRepository  # noqa: E402
from clusterlab.shared.models import CleaningOptions, ScalingOptions  # noqa: E402

FEATURES = ["tuoi", "thu_nhap", "diem_chi_tieu"]
METHODS = ["random", "kmeans++", "maximin"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", default=str(ROOT / "datasets" / "khach_hang.csv"))
    parser.add_argument("--k", type=int, default=4)
    parser.add_argument("--seed", type=int, default=50)
    parser.add_argument("--csv", help="ghi bảng kết quả ra tệp CSV")
    args = parser.parse_args()

    repository = InMemoryResultRepository()
    data = create_data_controller(repository)
    clustering = create_clustering_controller(repository)
    data.import_data(args.data)
    data.select_features(FEATURES)
    data.clean_data(CleaningOptions("drop"))
    prepared, report = data.normalize(ScalingOptions("zscore"))
    print(f"Dữ liệu: {prepared.X.shape[0]} dòng, {prepared.X.shape[1]} đặc trưng ({report.summary()})")
    clustering.set_dataset(prepared)

    all_rows, columns = [], None
    for n_init in (1, 10):
        clustering.configure(k=args.k, seed=args.seed, n_init=n_init)
        experiment = clustering.compare("init_method", METHODS)
        columns = experiment.COLUMNS
        print(f"\nK = {args.k}, seed = {args.seed}, n_init = {n_init}")
        print(f"  {'khởi tạo':<10} {'WCSS':>10} {'Silhouette':>11} {'số vòng':>8}")
        for row in experiment.to_rows():
            sil = "N/A" if row[7] is None else f"{row[7]:.4f}"
            print(f"  {row[1]:<10} {row[6]:>10.2f} {sil:>11} {row[8]:>8}")
        all_rows.extend(experiment.to_rows())

    if args.csv:
        path = data.export_table(args.csv, columns, all_rows)
        print(f"\nĐã ghi {path}")


if __name__ == "__main__":
    main()
