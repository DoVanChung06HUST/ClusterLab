"""Demo lõi phân cụm ClusterLab trên terminal (chưa có GUI).

Chạy từ thư mục gốc project:
    python scripts/demo_core.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from clusterlab.business.clustering import KMeansEngine  # noqa: E402
from clusterlab.business.evaluation import ClusterEvaluator, ElbowAnalyzer  # noqa: E402
from clusterlab.shared.interfaces import IterationObserver  # noqa: E402
from clusterlab.shared.models import KMeansConfig, PreparedDataset  # noqa: E402


class ConsolePrinter(IterationObserver):
    """Observer in trạng thái từng vòng lặp ra màn hình."""

    def on_iteration(self, snapshot):
        cents = "  ".join(f"({c[0]:.3f}, {c[1]:.3f})" for c in snapshot.centroids)
        print(f"  vòng {snapshot.iteration}: WCSS = {snapshot.wcss:.6f}  tâm: {cents}")
        print(f"          nhãn: {snapshot.labels.tolist()}")


def demo_six_points(engine, evaluator):
    print("=== 1. Bộ dữ liệu 6 điểm, K = 2 ===")
    X = np.array([[1, 1], [1, 3], [2, 2], [6, 5], [7, 4], [7, 6]], dtype=float)
    ds = PreparedDataset.from_array(X, row_ids=list("ABCDEF"))
    printer = ConsolePrinter()
    engine.subscribe(printer)
    for method in ("random", "kmeans++"):
        print(f"\n-- Khởi tạo: {method}, seed = 0")
        result = engine.fit(ds, KMeansConfig(k=2, init_method=method, seed=0))
        ev = evaluator.evaluate(result)
        print(f"  dừng: {result.stop_reason.value} sau {result.n_iter} vòng")
        for c in result.clusters:
            print(f"  cụm {c.cluster_id}: {list(c.row_ids)}  tâm = {c.centroid.coordinates.round(4).tolist()}")
        print(f"  WCSS = {ev.wcss:.6f} (16/3 = {16 / 3:.6f}), Silhouette = {ev.silhouette_text}")
    engine.unsubscribe(printer)


def demo_elbow(engine):
    print("\n=== 2. Elbow trên dữ liệu sinh ngẫu nhiên 3 cụm (seed = 0) ===")
    rng = np.random.default_rng(0)
    centers = np.array([[0, 0], [10, 0], [5, 9]], dtype=float)
    X = np.vstack([c + 0.5 * rng.standard_normal((40, 2)) for c in centers])
    ds = PreparedDataset.from_array(X)
    res = ElbowAnalyzer(engine).analyze(ds, range(1, 8), KMeansConfig(k=1, seed=0))
    for p in res.points:
        print(f"  K = {p.k}: WCSS = {p.wcss:.3f}")
    print(f"  K gợi ý: {res.suggested_k if res.suggested_k is not None else 'không có điểm gãy rõ ràng'}")


def main():
    engine = KMeansEngine()
    evaluator = ClusterEvaluator()
    demo_six_points(engine, evaluator)
    demo_elbow(engine)


if __name__ == "__main__":
    main()
