"""Cấu hình mặc định của ứng dụng, đọc từ configs/app_config.json."""

from __future__ import annotations

from dataclasses import dataclass, fields

from clusterlab.shared.exceptions import ConfigFileError


@dataclass(frozen=True)
class AppConfig:
    default_k: int = 3
    default_init_method: str = "kmeans++"
    default_max_iter: int = 300
    default_tolerance: float = 1e-4
    default_seed: int = 0
    default_n_init: int = 1
    elbow_k_min: int = 1
    elbow_k_max: int = 8
    default_scaling: str = "zscore"
    default_missing_strategy: str = "drop"
    preview_rows: int = 500
    sample_data_dir: str = "datasets"
    # 0: tính Silhouette trên toàn bộ điểm; > 0: ước lượng trên mẫu ngẫu nhiên cỡ này
    silhouette_sample_size: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        known = {f.name: f for f in fields(cls)}
        unknown = set(data) - set(known)
        if unknown:
            raise ConfigFileError(f"Khóa cấu hình không hợp lệ: {sorted(unknown)}")
        values = {}
        for name, value in data.items():
            expected = type(getattr(cls, name))
            if expected is float and isinstance(value, int) and not isinstance(value, bool):
                value = float(value)
            if not isinstance(value, expected) or isinstance(value, bool):
                raise ConfigFileError(f"'{name}' phải có kiểu {expected.__name__}")
            values[name] = value
        config = cls(**values)
        if config.elbow_k_max - config.elbow_k_min < 2 or config.elbow_k_min < 1:
            raise ConfigFileError("Khoảng K của Elbow cần ít nhất 3 giá trị nguyên dương")
        if (config.preview_rows < 1 or config.default_k < 1 or config.default_max_iter < 1
                or config.default_n_init < 1):
            raise ConfigFileError("preview_rows, default_k, default_max_iter, default_n_init phải dương")
        if config.silhouette_sample_size < 0 or 0 < config.silhouette_sample_size < 3:
            raise ConfigFileError("silhouette_sample_size phải bằng 0 hoặc từ 3 trở lên")
        return config
