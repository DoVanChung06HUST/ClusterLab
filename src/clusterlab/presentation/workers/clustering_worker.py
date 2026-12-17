"""Chạy tác vụ dài ở luồng nền để GUI không bị treo."""

from __future__ import annotations

import traceback
from typing import Callable

from PySide6.QtCore import QObject, QRunnable, Signal

from clusterlab.shared.interfaces import IterationObserver


class WorkerSignals(QObject):
    finished = Signal(object)
    failed = Signal(str)
    progress = Signal(int, float)  # vòng lặp, WCSS


class ClusteringWorker(QRunnable):
    """Bọc một hàm bất kỳ; kết quả hoặc lỗi trả về qua signal."""

    def __init__(self, fn: Callable, *args, **kwargs) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            result = self.fn(*self.args, **self.kwargs)
        except Exception as exc:  # lỗi được chuyển về luồng GUI để hiển thị
            traceback.print_exc()
            self.signals.failed.emit(f"{type(exc).__name__}: {exc}")
        else:
            self.signals.finished.emit(result)


class QtIterationObserver(IterationObserver):
    """Observer chuyển snapshot thành signal Qt (an toàn khi gọi từ luồng nền).

    Không kế thừa QObject vì metaclass của Qt xung đột với ABCMeta.
    """

    def __init__(self, signals: WorkerSignals) -> None:
        self._signals = signals

    def on_iteration(self, snapshot) -> None:
        self._signals.progress.emit(snapshot.iteration, snapshot.wcss)
