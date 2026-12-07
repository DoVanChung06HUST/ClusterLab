"""Ngoại lệ của phân hệ phân cụm."""

from clusterlab.shared.exceptions.base import ClusterLabError


class ClusteringError(ClusterLabError):
    """Lớp cơ sở cho lỗi trong quá trình phân cụm."""


class InvalidConfigError(ClusteringError, ValueError):
    """Cấu hình K-Means không hợp lệ (BR09–BR11)."""


class EmptyClusterError(ClusteringError):
    """Không khôi phục được phân hoạch có đủ K cụm không rỗng (BR14)."""


class ControllerStateError(ClusterLabError):
    """Gọi chức năng khi chưa đủ điều kiện, ví dụ chưa có dữ liệu hoặc chưa chạy."""


class ResultNotFoundError(ClusterLabError, KeyError):
    """Không có kết quả với run_id yêu cầu."""
