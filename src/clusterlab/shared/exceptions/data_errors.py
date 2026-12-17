"""Ngoại lệ của phân hệ dữ liệu."""

from clusterlab.shared.exceptions.base import ClusterLabError


class DataError(ClusterLabError):
    """Lỗi liên quan tới dữ liệu đầu vào."""


class DataFormatError(DataError, ValueError):
    """File không đúng định dạng CSV có tiêu đề hoặc JSON mảng bản ghi (BR01)."""


class UnsupportedFileTypeError(DataError):
    """Không có bộ đọc cho phần mở rộng của file."""


class EmptyDatasetError(DataError, ValueError):
    """Dữ liệu rỗng hoặc không còn dòng nào sau tiền xử lý (BR02)."""


class InvalidDataError(DataError, ValueError):
    """Dữ liệu không dùng được để phân cụm: NaN, Inf, không phải số (BR03)."""


class FeatureSelectionError(DataError, ValueError):
    """Lựa chọn đặc trưng không hợp lệ (BR06)."""


class RowNotFoundError(DataError, KeyError):
    """Không tìm thấy dòng theo ID khi chỉnh sửa."""


class CommandError(ClusterLabError):
    """Không thực hiện được Undo/Redo hoặc lệnh chỉnh sửa (BR05)."""


class ExportError(ClusterLabError):
    """Không lưu/xuất được kết quả (BR08)."""


class ConfigFileError(ClusterLabError):
    """File cấu hình thiếu hoặc sai định dạng."""
