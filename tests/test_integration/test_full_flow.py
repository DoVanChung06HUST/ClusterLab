"""Kiểm thử luồng đầy đủ qua hai controller, ghép nối như trong main.py."""

import csv
import json

import pytest

from clusterlab.data_access.repositories import InMemoryResultRepository
from clusterlab.business.controllers import create_clustering_controller, create_data_controller
from clusterlab.shared.models import CleaningOptions, ExportRequest, ScalingOptions
from clusterlab.shared.paths import resource_path


@pytest.fixture
def app():
    repository = InMemoryResultRepository()
    data = create_data_controller(repository)
    clustering = create_clustering_controller(repository)
    data.add_change_listener(lambda ds: clustering.invalidate())
    return data, clustering


def test_six_points_csv_end_to_end(app, tmp_path):
    data, clustering = app
    p = tmp_path / "sau_diem.csv"
    p.write_text("diem,x1,x2\nA,1,1\nB,1,3\nC,2,2\nD,6,5\nE,7,4\nF,7,6\n", encoding="utf-8")
    data.import_data(p)
    data.select_features(["x1", "x2"])
    prepared, _ = data.normalize(ScalingOptions("none"))
    clustering.set_dataset(prepared)
    clustering.configure(k=2, init_method="kmeans++", seed=0)
    result = clustering.run()
    evaluation = clustering.evaluate()
    assert result.wcss == pytest.approx(16 / 3)
    assert evaluation.silhouette is not None

    out = data.export_result(ExportRequest(result.run_id, tmp_path / "kq.json", "json"), evaluation)
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["wcss"] == pytest.approx(16 / 3)
    assert {a["row_id"] for a in saved["assignments"]} == {1, 2, 3, 4, 5, 6}


def test_editing_data_invalidates_current_result_but_keeps_history(app, tmp_path):
    data, clustering = app
    data.import_data(resource_path("datasets", "ba_cum.csv"))
    data.select_features(["x1", "x2"])
    prepared, _ = data.normalize(ScalingOptions("zscore"))
    clustering.set_dataset(prepared)
    clustering.configure(k=3, seed=0)
    result = clustering.run()

    data.update_cell(1, "x1", 100)  # BR08
    assert clustering.current_result is None
    assert clustering.dataset is None
    assert result in clustering.list_results()
    assert data.is_stale(result.prepared_dataset)
    data.save_result(result)
    data.save_result(result)
    assert clustering.list_results() == [result]
    request = ExportRequest(result.run_id, tmp_path / "history.json", "json")
    saved = json.loads(data.export_result(request).read_text(encoding="utf-8"))
    assert saved["run_id"] == result.run_id
    assert saved["wcss"] == pytest.approx(result.wcss)


def test_customer_sample_full_pipeline(app, tmp_path):
    data, clustering = app
    data.import_data(resource_path("datasets", "khach_hang.csv"))
    data.select_features(["tuoi", "thu_nhap", "diem_chi_tieu"])
    report = data.clean_data(CleaningOptions("drop"))
    assert report.rows_dropped == 3
    prepared, _ = data.normalize(ScalingOptions("zscore"))
    clustering.set_dataset(prepared)
    clustering.configure(k=2, seed=2)
    elbow = clustering.suggest_k(range(1, 9))
    assert elbow.suggested_k == 4
    clustering.configure(k=4, seed=2)
    result = clustering.run()
    out = data.export_result(ExportRequest(result.run_id, tmp_path / "kq.csv"))
    with open(out, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 197
    assert {int(r["cluster_id"]) for r in rows} == {1, 2, 3, 4}
    experiment = clustering.compare("init_method", ["random", "kmeans++", "maximin"])
    assert len(experiment.evaluations) == 3
