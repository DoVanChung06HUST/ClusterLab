"""Đo thời gian phân cụm và tính Silhouette theo kích thước dữ liệu.

Dữ liệu: 4 cụm Gauss trong không gian 3 chiều (độ lệch chuẩn 1, tâm cách nhau
6 đơn vị), K = 4, K-Means++, seed 0. Mỗi cấu hình đo một lần.

    python scripts/benchmark.py
    python scripts/benchmark.py --sizes 1000 5000 --repeat 3
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from clusterlab.business.clustering import KMeansEngine  # noqa: E402
from clusterlab.business.evaluation import ClusterEvaluator  # noqa: E402
from clusterlab.shared.models import KMeansConfig, PreparedDataset  # noqa: E402

CENTERS = np.array([[0, 0, 0], [6, 0, 0], [0, 6, 0], [0, 0, 6]], dtype=float)


def make_data(n: int, seed: int = 0) -> PreparedDataset:
    rng = np.random.default_rng(seed)
    X = np.vstack([rng.normal(c, 1.0, size=(n // len(CENTERS), 3)) for c in CENTERS])
    return PreparedDataset.from_array(X)


def best_time(fn, repeat: int) -> tuple[float, object]:
    best, out = float("inf"), None
    for _ in range(repeat):
        start = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - start)
    return best, out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 2000, 5000, 10000])
    parser.add_argument("--repeat", type=int, default=1, help="số lần đo, lấy thời gian nhỏ nhất")
    args = parser.parse_args()

    engine, evaluator = KMeansEngine(), ClusterEvaluator()
    print(f"{'n':>7} {'vòng':>5} {'fit n_init=1':>14} {'fit n_init=10':>14} {'Silhouette':>12}")
    for n in args.sizes:
        data = make_data(n)
        t1, result = best_time(lambda: engine.fit(data, KMeansConfig(k=4, seed=0)), args.repeat)
        t10, _ = best_time(lambda: engine.fit(data, KMeansConfig(k=4, seed=0, n_init=10)), args.repeat)
        ts, _ = best_time(lambda: evaluator.compute_silhouette(data.X, result.labels), args.repeat)
        print(f"{n:>7} {result.n_iter:>5} {t1 * 1000:>11.1f} ms {t10 * 1000:>11.1f} ms {ts * 1000:>9.0f} ms")


if __name__ == "__main__":
    main()
