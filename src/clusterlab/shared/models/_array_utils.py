"""Hàm tiện ích nội bộ cho các model chứa mảng NumPy."""

import numpy as np


def readonly_copy(a, dtype=None) -> np.ndarray:
    """Sao chép mảng và khóa ghi.

    dataclass(frozen=True) chỉ chặn gán lại thuộc tính, không chặn sửa nội
    dung mảng, nên các model lưu bản sao chỉ đọc.
    """
    arr = np.array(a, dtype=dtype, copy=True)
    arr.flags.writeable = False
    return arr
