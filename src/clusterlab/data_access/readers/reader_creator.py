"""Factory Method cho việc nhập dữ liệu (UC01).

ReaderCreator (Creator) định nghĩa quy trình nhập chung trong
load() và để lớp con quyết định tạo bộ đọc nào qua factory method
create_reader(). Thêm định dạng mới chỉ cần thêm một cặp Reader/ReaderCreator và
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


class ReaderCreator(ABC):
    @abstractmethod
    def create_reader(self) -> DatasetReader:
        """Factory method: lớp con trả về bộ đọc phù hợp định dạng."""

    def load(self, path) -> Dataset:
        path = Path(path)
        if not path.is_file():
            raise DataFormatError(f"Không tìm thấy file: {path}")
        dataset = self.create_reader().read(path)
        if dataset.n_rows == 0:  # BR02
            raise EmptyDatasetError(f"{path.name}: không có dữ liệu")
        return dataset


class CSVReaderCreator(ReaderCreator):
    def create_reader(self) -> DatasetReader:
        return CSVReader()


class TSVReaderCreator(ReaderCreator):
    def create_reader(self) -> DatasetReader:
        return TSVReader()


class JSONReaderCreator(ReaderCreator):
    def create_reader(self) -> DatasetReader:
        return JSONReader()


class ReaderCreatorRegistry:
    """Chọn ReaderCreator theo phần mở rộng file."""

    def __init__(self) -> None:
        self._creators: dict[str, ReaderCreator] = {}

    def register(self, extension: str, creator: ReaderCreator) -> None:
        self._creators[extension.lower().lstrip(".")] = creator

    @property
    def extensions(self) -> tuple:
        return tuple(self._creators)

    def creator_for(self, path) -> ReaderCreator:
        ext = Path(path).suffix.lower().lstrip(".")
        if ext not in self._creators:
            supported = ", ".join(self._creators)
            raise UnsupportedFileTypeError(f"Không hỗ trợ file .{ext} (hỗ trợ: {supported})")
        return self._creators[ext]


def default_reader_creator_registry() -> ReaderCreatorRegistry:
    registry = ReaderCreatorRegistry()
    registry.register("csv", CSVReaderCreator())
    registry.register("tsv", TSVReaderCreator())
    registry.register("json", JSONReaderCreator())
    return registry
