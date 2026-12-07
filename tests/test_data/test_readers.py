import json

import pytest

from clusterlab.data_access.readers import (
    CSVImporter,
    DatasetImporter,
    JSONImporter,
    TSVImporter,
    default_importer_registry,
)
from clusterlab.data_access.readers.csv_reader import CSVReader
from clusterlab.shared.exceptions import (
    DataFormatError,
    EmptyDatasetError,
    UnsupportedFileTypeError,
)
from clusterlab.shared.interfaces import DatasetReader
from clusterlab.shared.models import FeatureType


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_csv_reads_types_and_missing(tmp_path):
    p = write(tmp_path, "a.csv", "ten,x,y\nA,1,2.5\nB,,3\nC,4,abc\nD,5,6\nE,6,7\n")
    ds = CSVImporter().import_dataset(p)
    assert ds.n_rows == 5
    assert [f.feature_type for f in ds.features] == [FeatureType.TEXT, FeatureType.NUMERIC, FeatureType.NUMERIC]
    assert ds.get_row(2).values == ("B", None, 3.0)
    # 4/5 ô của y là số nên y vẫn là cột số, "abc" giữ lại để bước làm sạch xử lý
    assert ds.get_row(3).values[2] == "abc"
    assert [r.row_id for r in ds.rows] == [1, 2, 3, 4, 5]


@pytest.mark.parametrize(
    "text",
    [
        "1,2\n3,4\n",          # thiếu tiêu đề
        "x,,y\n1,2,3\n",        # cột không tên
        "x,x\n1,2\n",           # tên cột trùng
    ],
)
def test_csv_bad_header_rejected(tmp_path, text):
    with pytest.raises(DataFormatError):
        CSVImporter().import_dataset(write(tmp_path, "b.csv", text))


def test_csv_empty_rejected(tmp_path):
    with pytest.raises(EmptyDatasetError):
        CSVImporter().import_dataset(write(tmp_path, "c.csv", ""))
    with pytest.raises(EmptyDatasetError):
        CSVImporter().import_dataset(write(tmp_path, "d.csv", "x,y\n"))


def test_missing_file_rejected(tmp_path):
    with pytest.raises(DataFormatError):
        CSVImporter().import_dataset(tmp_path / "khong_co.csv")


def test_json_array_of_records(tmp_path):
    records = [{"x": 1, "y": 2, "nhan": "a"}, {"x": 3, "nhan": "b"}, {"x": 5, "y": 6, "nhan": "c"}]
    p = write(tmp_path, "a.json", json.dumps(records))
    ds = JSONImporter().import_dataset(p)
    assert ds.feature_names == ("x", "y", "nhan")
    assert ds.get_row(2).values == (3.0, None, "b")


@pytest.mark.parametrize(
    "text, error",
    [
        ('{"x": 1}', DataFormatError),
        ("[1, 2, 3]", DataFormatError),
        ('[{"x": [1, 2]}]', DataFormatError),
        ("[{x: 1}]", DataFormatError),
        ("[]", EmptyDatasetError),
    ],
)
def test_json_invalid_rejected(tmp_path, text, error):
    with pytest.raises(error):
        JSONImporter().import_dataset(write(tmp_path, "b.json", text))


def test_tsv_extends_csv(tmp_path):
    ds = TSVImporter().import_dataset(write(tmp_path, "a.tsv", "x\ty\n1\t2\n3\t4\n"))
    assert ds.feature_names == ("x", "y")
    assert isinstance(TSVImporter().create_reader(), CSVReader)


def test_registry_picks_importer_by_extension(tmp_path):
    reg = default_importer_registry()
    assert isinstance(reg.importer_for("a.CSV"), CSVImporter)
    assert isinstance(reg.importer_for("a.json"), JSONImporter)
    with pytest.raises(UnsupportedFileTypeError):
        reg.importer_for("a.xlsx")


def test_new_format_can_be_registered(tmp_path):
    """Factory Method: thêm định dạng mới mà không sửa code cũ."""

    class SemicolonImporter(DatasetImporter):
        def create_reader(self) -> DatasetReader:
            return CSVReader(delimiter=";")

    reg = default_importer_registry()
    reg.register("scsv", SemicolonImporter())
    p = write(tmp_path, "a.scsv", "x;y\n1;2\n")
    assert reg.importer_for(p).import_dataset(p).get_row(1).values == (1.0, 2.0)


def test_sample_datasets_load():
    from clusterlab.shared.paths import resource_path

    reg = default_importer_registry()
    for name in ("ba_cum.csv", "khach_hang.csv"):
        p = resource_path("datasets", name)
        assert reg.importer_for(p).import_dataset(p).n_rows > 0
