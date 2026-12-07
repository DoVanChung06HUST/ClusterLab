"""Khung vẽ Matplotlib nhúng trong Qt và các hàm vẽ."""

from __future__ import annotations

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from clusterlab.presentation.style import CLUSTER_COLORS, MUTED, NAVY, NAVY_DARK, apply_matplotlib_style


class PlotCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None) -> None:
        apply_matplotlib_style()
        self.figure = Figure(figsize=(6, 4.5), dpi=100, layout="constrained")
        super().__init__(self.figure)
        self.setParent(parent)
        self.ax = self.figure.add_subplot(111)

    def clear(self, message: str = "") -> None:
        self.ax.clear()
        if message:
            self.ax.text(0.5, 0.5, message, ha="center", va="center", transform=self.ax.transAxes,
                         color=MUTED, fontsize=11)
            self.ax.set_axis_off()
        self.draw_idle()


def draw_iteration(canvas: PlotCanvas, X, snapshot, feature_names, x_idx: int, y_idx: int, total: int) -> None:
    ax = canvas.ax
    ax.clear()
    ax.set_axis_on()
    xs = X[:, x_idx]
    ys = X[:, y_idx] if X.shape[1] > 1 else np.zeros(len(X))
    k = snapshot.centroids.shape[0]
    for j in range(1, k + 1):
        mask = snapshot.labels == j
        color = CLUSTER_COLORS[(j - 1) % len(CLUSTER_COLORS)]
        ax.scatter(xs[mask], ys[mask], s=26, color=color, alpha=0.8, edgecolors="white",
                   linewidths=0.5, label=f"Cụm {j} ({int(mask.sum())})")
    cx = snapshot.centroids[:, x_idx]
    cy = snapshot.centroids[:, y_idx] if X.shape[1] > 1 else np.zeros(k)
    ax.scatter(cx, cy, marker="X", s=210, c=NAVY_DARK, edgecolors="white", linewidths=2,
               label="Tâm cụm", zorder=5)
    ax.set_xlabel(feature_names[x_idx])
    ax.set_ylabel(feature_names[y_idx] if X.shape[1] > 1 else "")
    ax.set_title(f"Vòng {snapshot.iteration}/{total - 1}   ·   WCSS = {snapshot.wcss:.4f}", loc="left")
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), borderaxespad=0)
    canvas.draw_idle()


def draw_elbow(canvas: PlotCanvas, elbow_result) -> None:
    ax = canvas.ax
    ax.clear()
    ax.set_axis_on()
    ks = [p.k for p in elbow_result.points]
    ws = [p.wcss for p in elbow_result.points]
    ax.fill_between(ks, ws, min(ws), color=NAVY, alpha=0.06)
    ax.plot(ks, ws, "-", color=NAVY, linewidth=2.2)
    ax.scatter(ks, ws, s=46, color="white", edgecolors=NAVY, linewidths=2, zorder=3)
    if elbow_result.suggested_k is not None and elbow_result.suggested_k in ks:
        ks_best = elbow_result.suggested_k
        w_best = ws[ks.index(ks_best)]
        ax.axvline(ks_best, color="#e15759", linestyle="--", linewidth=1.4)
        ax.scatter([ks_best], [w_best], s=110, color="#e15759", edgecolors="white", linewidths=2,
                   zorder=4, label=f"K gợi ý = {ks_best}")
        ax.legend(loc="upper right")
        title = f"Elbow Method: K gợi ý = {ks_best}"
    else:
        title = "Elbow Method: không có điểm gãy rõ ràng"
    ax.set_xticks(ks)
    ax.set_xlabel("Số cụm K")
    ax.set_ylabel("WCSS")
    ax.set_title(title, loc="left")
    canvas.draw_idle()
