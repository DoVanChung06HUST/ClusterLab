import csv
import json

import numpy as np
import pytest

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.evaluation import ClusterEvaluator
from clusterlab.business.preprocessing import DataPreprocessor
from clusterlab.data_access.config_loader import load_app_config
from clusterlab.data_access.exporters import ResultExporter
from clusterlab.data_access.repositories import InMemoryResultRepository
from clusterlab.shared.exceptions import ConfigFileError, ExportError, ResultNotFoundError
from clusterlab.shared.models import (
    CleaningOptions,
    DataRow,
    Dataset,
    ExportRequest,
    Feature,
    FeatureSelection,
    KMeansConfig,
    ScalingOptions,
)

from conftest import SIX_POINTS


@pytest.fixture
def run():
    ds = Dataset("sau_diem", [Feature("x1"), Feature("x2")],
                 [DataRow(i + 10, tuple(p)) for i, p in enumerate(SIX_POINTS)])
    prepared, _ = DataPreprocessor().prepare(
        ds, FeatureSelection(("x1", "x2")), CleaningOptions(), ScalingOptions("zscore"))
    result = KMeansEngine().fit(prepared, KMeansConfig(k=2, seed=0))
    return result, ClusterEvaluator().evaluate(result)


def test_csv_export_matches_row_ids_and_original_values(run, tmp_path):
    result, ev = run
    path = ResultExporter().export(ExportRequest(result.run_id, tmp_path / "kq.csv", "csv"), result, ev)
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert [int(r["row_id"]) for r in rows] == [10, 11, 12, 13, 14, 15]
    assert [int(r["cluster_id"]) for r in rows] == result.labels.tolist()
    assert [float(r["x1"]) for r in rows] == pytest.approx(SIX_POINTS[:, 0])  # thang gốc


def test_json_export_has_config_and_original_centroids(run, tmp_path):
    result, ev = run
    path = ResultExporter().export(ExportRequest(result.run_id, tmp_path / "kq", "json"), result, ev)
    assert path.suffix == ".json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["run_id"] == result.run_id and data["config"]["k"] == 2
    assert data["wcss"] == pytest.approx(result.wcss)
    cents = sorted(tuple(c["centroid_original"]) for c in data["clusters"])
    assert np.allclose(cents, [(4 / 3, 2), (20 / 3, 5)])
    assert len(data["assignments"]) == 6


def test_export_rejects_mismatched_run(run, tmp_path):
    result, ev = run
    with pytest.raises(ExportError):
        ResultExporter().export(ExportRequest("khac", tmp_path / "a.csv"), result, ev)


def test_repository():
    repo = InMemoryResultRepository()
    with pytest.raises(ResultNotFoundError):
        repo.get("x")


def test_repository_save_get(run):
    result, _ = run
    repo = InMemoryResultRepository()
    repo.save(result)
    assert repo.get(result.run_id) is result and repo.list_all() == [result]


def test_config_loader(tmp_path):
    cfg = load_app_config()  # file trong configs/
    assert cfg.elbow_k_max - cfg.elbow_k_min >= 2
    assert load_app_config(tmp_path / "khong_co.json").default_k == 3
    bad = tmp_path / "bad.json"
    bad.write_text('{"default_k": "ba"}', encoding="utf-8")
    with pytest.raises(ConfigFileError):
        load_app_config(bad)
    bad.write_text('{"khoa_la": 1}', encoding="utf-8")
    with pytest.raises(ConfigFileError):
        load_app_config(bad)


def test_export_table_formats_cells(tmp_path):
    path = ResultExporter().export_table(
        tmp_path / "bang", ["k", "wcss", "silhouette", "suggested"],
        [(2, 12.3456789, 0.5, False), (3, 4.0, None, True)],
    )
    assert path.suffix == ".csv"
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    assert rows == [["k", "wcss", "silhouette", "suggested"],
                    ["2", "12.3457", "0.5", "0"],
                    ["3", "4", "N/A", "1"]]


def test_export_table_unwritable_path_raises(tmp_path):
    blocker = tmp_path / "file.txt"
    blocker.write_text("x")
    with pytest.raises(ExportError):
        ResultExporter().export_table(blocker / "sub" / "bang.csv", ["a"], [(1,)])


def test_config_silhouette_sample_size(tmp_path):
    assert load_app_config().silhouette_sample_size == 0
    path = tmp_path / "cfg.json"
    path.write_text('{"silhouette_sample_size": 2000}', encoding="utf-8")
    assert load_app_config(path).silhouette_sample_size == 2000
    path.write_text('{"silhouette_sample_size": 2}', encoding="utf-8")
    with pytest.raises(ConfigFileError):
        load_app_config(path)
