import numpy as np
import pytest

from clusterlab.business.preprocessing import (
    DataCleaner,
    DataPreprocessor,
    FeatureSelector,
    MinMaxScaler,
    RobustScaler,
    StandardScaler,
)
from clusterlab.shared.exceptions import EmptyDatasetError, FeatureSelectionError, InvalidDataError
from clusterlab.shared.models import (
    CleaningOptions,
    DataRow,
    Dataset,
    Feature,
    FeatureSelection,
    ScalingMethod,
    ScalingOptions,
)


def test_feature_selection_rules(small_dataset):
    sel = FeatureSelector()
    assert sel.select(small_dataset, ["y", "x"]).feature_names == ("y", "x")  # giữ thứ tự (BR06)
    for bad in ([], ["x", "x"], ["khong_co"], ["ten"]):
        with pytest.raises(FeatureSelectionError):
            sel.select(small_dataset, bad)


def test_clean_drop_rows(small_dataset):
    out = DataCleaner().clean(small_dataset, FeatureSelection(("x", "y")), CleaningOptions("drop"))
    assert out.row_ids == (1, 4, 5)
    r = out.report
    assert (r.missing_values, r.invalid_values, r.rows_dropped) == (1, 1, 2)
    assert np.isfinite(out.X).all()


def test_clean_fill_mean_and_median(small_dataset):
    sel = FeatureSelection(("x", "y"))
    mean = DataCleaner().clean(small_dataset, sel, CleaningOptions("mean"))
    assert mean.row_ids == (1, 2, 3, 4, 5)
    assert mean.X[1, 0] == pytest.approx(np.mean([1, 3, 5, 1]))
    assert mean.report.values_imputed == 2
    median = DataCleaner().clean(small_dataset, sel, CleaningOptions("median"))
    assert median.X[2, 1] == pytest.approx(np.median([10, 20, 40, 10]))


def test_clean_drop_duplicates(small_dataset):
    out = DataCleaner().clean(small_dataset, FeatureSelection(("x", "y")), CleaningOptions("drop", True))
    assert out.row_ids == (1, 4)
    assert out.report.duplicates_removed == 1


def test_clean_fails_when_nothing_left():
    ds = Dataset("t", [Feature("x")], [DataRow(1, (None,)), DataRow(2, ("abc",))])
    with pytest.raises(EmptyDatasetError):
        DataCleaner().clean(ds, FeatureSelection(("x",)), CleaningOptions("drop"))
    with pytest.raises(InvalidDataError):
        DataCleaner().clean(ds, FeatureSelection(("x",)), CleaningOptions("mean"))


@pytest.mark.parametrize("scaler", [StandardScaler(), MinMaxScaler(), RobustScaler()])
def test_constant_column_scaled_to_zero_and_inverse_exact(scaler):
    X = np.array([[1.0, 5.0], [2.0, 5.0], [4.0, 5.0], [9.0, 5.0]])
    params = scaler.fit(X, ("a", "b"))
    Z = params.transform(X)
    assert np.allclose(Z[:, 1], 0.0)  # BR07
    assert params.constant_columns == ("b",)
    assert np.allclose(params.inverse_transform(Z), X)


def test_zscore_and_minmax_values():
    X = np.array([[0.0], [5.0], [10.0]])
    z = StandardScaler().fit(X, ("a",)).transform(X)
    assert z.mean() == pytest.approx(0) and z.std() == pytest.approx(1)
    m = MinMaxScaler().fit(X, ("a",)).transform(X)
    assert m.ravel().tolist() == [0.0, 0.5, 1.0]


def test_prepare_builds_prepared_dataset(small_dataset):
    prepared, report = DataPreprocessor().prepare(
        small_dataset, FeatureSelection(("x", "c")), CleaningOptions("drop"), ScalingOptions("zscore")
    )
    assert prepared.feature_names == ("x", "c")
    assert prepared.row_ids == (1, 3, 4, 5)
    assert prepared.scaling.method is ScalingMethod.ZSCORE
    assert prepared.source_version == small_dataset.version
    assert np.allclose(prepared.X[:, 1], 0.0)
    assert np.allclose(prepared.to_original_scale(prepared.X)[:, 0], [1, 3, 5, 1])
    assert report.rows_after == 4
