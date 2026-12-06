"""Khung vẽ Matplotlib nhúng trong Qt và các hàm vẽ."""

from __future__ import annotations

import matplotlib
import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class PlotCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None) -> None:
        self.figure = Figure(figsize=(6, 4.5), tight_layout=True)
        super().__init__(self.figure)
        self.setParent(parent)
        self.ax = self.figure.add_subplot(111)

    def clear(self, message: str = "") -> None:
        self.ax.clear()
        if message:
            self.ax.text(0.5, 0.5, message, ha="center", va="center", transform=self.ax.transAxes)
            self.ax.set_axis_off()
        self.draw_idle()


def draw_iteration(canvas: PlotCanvas, X, snapshot, feature_names, x_idx: int, y_idx: int, total: int) -> None:
    ax = canvas.ax
    ax.clear()
    ax.set_axis_on()
    xs = X[:, x_idx]
    ys = X[:, y_idx] if X.shape[1] > 1 else np.zeros(len(X))
    k = snapshot.centroids.shape[0]
    cmap = matplotlib.colormaps["tab10"]
    for j in range(1, k + 1):
        mask = snapshot.labels == j
        ax.scatter(xs[mask], ys[mask], s=18, color=cmap((j - 1) % 10), alpha=0.75, label=f"Cụm {j}")
    cx = snapshot.centroids[:, x_idx]
    cy = snapshot.centroids[:, y_idx] if X.shape[1] > 1 else np.zeros(k)
    ax.scatter(cx, cy, marker="X", s=180, c="black", edgecolors="white", linewidths=1.5, label="Tâm cụm")
    ax.set_xlabel(feature_names[x_idx])
    ax.set_ylabel(feature_names[y_idx] if X.shape[1] > 1 else "")
    ax.set_title(f"Vòng {snapshot.iteration}/{total - 1}   WCSS = {snapshot.wcss:.4f}")
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.3)
    canvas.draw_idle()


def draw_elbow(canvas: PlotCanvas, elbow_result) -> None:
    ax = canvas.ax
    ax.clear()
    ax.set_axis_on()
    ks = [p.k for p in elbow_result.points]
    ws = [p.wcss for p in elbow_result.points]
    ax.plot(ks, ws, "o-", color="#1f3b73")
    if elbow_result.suggested_k is not None:
        ax.axvline(elbow_result.suggested_k, color="#d62728", linestyle="--",
                   label=f"K gợi ý = {elbow_result.suggested_k}")
        ax.legend()
        title = f"Elbow Method: K gợi ý = {elbow_result.suggested_k}"
    else:
        title = "Elbow Method: không có điểm gãy rõ ràng"
    ax.set_xticks(ks)
    ax.set_xlabel("Số cụm K")
    ax.set_ylabel("WCSS")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    canvas.draw_idle()
