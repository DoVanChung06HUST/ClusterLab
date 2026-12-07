"""Factory Method cho việc nhập dữ liệu (UC01).

DatasetImporter (Creator) định nghĩa quy trình nhập chung trong
import_dataset() và để lớp con quyết định tạo bộ đọc nào qua factory method
create_reader(). Thêm định dạng mới chỉ cần thêm một cặp Reader/Importer và
đăng ký phần mở rộng, không sửa DataController.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from clusterlab.data_access.readers.csv_reader import CSVReader
from clusterlab.data_access.readers.json_reader import JSONReader
from clusterlab.data_access.readers.tsv_reader import TSVReader
from clusterlab.shared.exceptions import DataFormatError, EmptyDatasetError, UnsupportedFileTypeError
from clusterlab.shared.interfaces import DatasetReader
from clusterlab.shared.models import Dataset


class DatasetImporter(ABC):
    @abstractmethod
    def create_reader(self) -> DatasetReader:
        """Factory method: lớp con trả về bộ đọc phù hợp định dạng."""

    def import_dataset(self, path) -> Dataset:
        path = Path(path)
        if not path.is_file():
            raise DataFormatError(f"Không tìm thấy file: {path}")
        dataset = self.create_reader().read(path)
        if dataset.n_rows == 0:  # BR02
            raise EmptyDatasetError(f"{path.name}: không có dữ liệu")
        return dataset


class CSVImporter(DatasetImporter):
    def create_reader(self) -> DatasetReader:
        return CSVReader()


class TSVImporter(DatasetImporter):
    def create_reader(self) -> DatasetReader:
        return TSVReader()


class JSONImporter(DatasetImporter):
    def create_reader(self) -> DatasetReader:
        return JSONReader()


class ImporterRegistry:
    """Chọn Importer theo phần mở rộng file."""

    def __init__(self) -> None:
        self._importers: dict[str, DatasetImporter] = {}

    def register(self, extension: str, importer: DatasetImporter) -> None:
        self._importers[extension.lower().lstrip(".")] = importer

    @property
    def extensions(self) -> tuple:
        return tuple(self._importers)

    def importer_for(self, path) -> DatasetImporter:
        ext = Path(path).suffix.lower().lstrip(".")
        if ext not in self._importers:
            supported = ", ".join(self._importers)
            raise UnsupportedFileTypeError(f"Không hỗ trợ file .{ext} (hỗ trợ: {supported})")
        return self._importers[ext]


def default_importer_registry() -> ImporterRegistry:
    registry = ImporterRegistry()
    registry.register("csv", CSVImporter())
    registry.register("tsv", TSVImporter())
    registry.register("json", JSONImporter())
    return registry
