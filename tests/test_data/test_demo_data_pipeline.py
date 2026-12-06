"""Kiểm thử cho bản demo đọc CSV và tiền xử lý (Duy sẽ thay/hoàn thiện)."""

import numpy as np
import pandas as pd
import pytest

from clusterlab.business.preprocessing import DataPreprocessor
from clusterlab.data_access.readers.csv_reader import CSVReader
from clusterlab.shared.exceptions import InvalidDataError


@pytest.fixture
def frame():
    return pd.DataFrame(
        {
            "ten": ["a", "b", "c", "d"],
            "x": [1.0, 2.0, None, 4.0],
            "y": [10, 10, 10, 10],
            "z": ["1", "2", "3", "x"],
        }
    )


def test_numeric_columns(frame):
    assert DataPreprocessor.numeric_columns(frame) == ["x", "y"]


def test_prepare_drops_missing_and_keeps_row_numbers(frame):
    ds, report = DataPreprocessor().prepare(frame, ["x", "y"], scaling="none")
    assert ds.row_ids == (1, 2, 4)
    assert report.rows_dropped == 1
    assert ds.feature_names == ("x", "y")


def test_zscore_constant_column_becomes_zero(frame):
    ds, _ = DataPreprocessor().prepare(frame, ["x", "y"], scaling="zscore")
    assert np.allclose(ds.X[:, 1], 0.0)
    assert ds.X[:, 0].mean() == pytest.approx(0.0)
    assert ds.X[:, 0].std() == pytest.approx(1.0)


def test_minmax_range(frame):
    ds, _ = DataPreprocessor().prepare(frame, ["x"], scaling="minmax")
    assert ds.X.min() == 0.0 and ds.X.max() == 1.0


@pytest.mark.parametrize("features", [[], ["x", "x"], ["khong_co"]])
def test_bad_feature_selection(frame, features):
    with pytest.raises(InvalidDataError):
        DataPreprocessor().prepare(frame, features)


def test_csv_reader(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("x,y\n1,2\n3,4\n", encoding="utf-8")
    assert CSVReader().read(p).shape == (2, 2)
    with pytest.raises(InvalidDataError):
        CSVReader().read(tmp_path / "khong_co.csv")
    empty = tmp_path / "b.csv"
    empty.write_text("", encoding="utf-8")
    with pytest.raises(InvalidDataError):
        CSVReader().read(empty)
