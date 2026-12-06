"""Ngoại lệ của phân hệ phân cụm.

Package shared.exceptions do Duy phụ trách; file này chỉ chứa các ngoại lệ
mà lõi K-Means cần, sẽ gộp lại khi thống nhất.
"""


class ClusteringError(Exception):
    """Lớp cơ sở cho lỗi trong quá trình phân cụm."""


class InvalidConfigError(ClusteringError, ValueError):
    """Cấu hình K-Means không hợp lệ (BR09–BR11)."""


class InvalidDataError(ClusteringError, ValueError):
    """Dữ liệu đầu vào không dùng được để phân cụm (BR02, BR03)."""


class EmptyClusterError(ClusteringError):
    """Không khôi phục được phân hoạch có đủ K cụm không rỗng (BR14)."""


class ControllerStateError(ClusteringError):
    """Gọi chức năng khi chưa đủ điều kiện, ví dụ chưa có dữ liệu hoặc chưa chạy."""
