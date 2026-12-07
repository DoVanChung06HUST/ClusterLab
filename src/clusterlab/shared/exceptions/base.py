"""Gốc của mọi ngoại lệ nghiệp vụ trong ClusterLab.

GUI chỉ cần bắt ClusterLabError để hiển thị thông báo thống nhất; lỗi khác
được coi là lỗi lập trình.
"""


class ClusterLabError(Exception):
    """Lớp cơ sở cho mọi lỗi nghiệp vụ của ứng dụng."""
