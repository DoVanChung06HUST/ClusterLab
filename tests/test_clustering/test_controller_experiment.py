import pytest

from clusterlab.business.controllers import create_clustering_controller
from clusterlab.business.evaluation import ExperimentRunner
from clusterlab.shared.exceptions import ControllerStateError, InvalidConfigError, ResultNotFoundError
from clusterlab.shared.interfaces import IterationObserver
from clusterlab.shared.models import KMeansConfig, PreparedDataset

from conftest import SIX_POINTS, DictResultRepository


class Counter(IterationObserver):
    def __init__(self):
        self.n = 0

    def on_iteration(self, snapshot):
        self.n += 1


@pytest.fixture
def controller(six_points):
    c = create_clustering_controller(DictResultRepository())
    c.set_dataset(six_points)
    c.configure(k=2, init_method="kmeans++", seed=0)
    return c


def test_run_get_iteration_and_evaluate(controller):
    obs = Counter()
    result = controller.run(observer=obs)
    assert obs.n == controller.iteration_count() == len(result.history)
    assert controller.get_iteration(0).iteration == 0
    assert controller.evaluate().wcss == pytest.approx(16 / 3)
    assert controller.evaluate(result.run_id).run_id == result.run_id
    with pytest.raises(IndexError):
        controller.get_iteration(len(result.history))


def test_observer_is_removed_after_run(controller):
    obs = Counter()
    controller.run(observer=obs)
    first = obs.n
    controller.run()
    assert obs.n == first


def test_missing_state_raises():
    c = create_clustering_controller(DictResultRepository())
    with pytest.raises(ControllerStateError):
        c.run()
    c.set_dataset(PreparedDataset.from_array(SIX_POINTS))
    with pytest.raises(ControllerStateError):
        c.run()  # chưa configure
    c.configure(k=2, seed=0)
    with pytest.raises(ControllerStateError):
        c.get_iteration(0)  # chưa chạy
    with pytest.raises(ResultNotFoundError):
        c.evaluate("khong-co")


def test_invalid_configure_rejected(controller):
    with pytest.raises(InvalidConfigError):
        controller.configure(k=0)


def test_new_dataset_invalidates_current_but_keeps_history(controller, six_points):
    result = controller.run()
    controller.set_dataset(six_points)
    assert controller.current_result is None
    assert result in controller.list_results()
    assert controller.evaluate(result.run_id).wcss == pytest.approx(16 / 3)


def test_suggest_k(three_blobs):
    c = create_clustering_controller(DictResultRepository())
    c.set_dataset(three_blobs)
    c.configure(k=2, seed=0)
    assert c.suggest_k(range(1, 8)).suggested_k == 3


def test_compare_init_methods(controller):
    exp = controller.compare("init_method", ["random", "kmeans++"])
    assert exp.values == ("random", "kmeans++")
    assert len(exp.evaluations) == 2
    for run, ev in zip(exp.runs, exp.evaluations):
        assert ev.run_id == run.run_id
        assert run.config.k == 2 and run.config.seed == 0  # tham số khác giữ nguyên
        assert run.prepared_dataset is controller.dataset
    assert {r.run_id for r in exp.runs} <= {r.run_id for r in controller.list_results()}


def test_compare_k_values(three_blobs):
    exp = ExperimentRunner().run(three_blobs, KMeansConfig(k=2, seed=1), "k", [2, 3, 4])
    assert exp.values == (2, 3, 4)
    wcss = [e.wcss for e in exp.evaluations]
    assert wcss[1] < wcss[0]


def test_experiment_rows_follow_runs(three_blobs):
    exp = ExperimentRunner().run(three_blobs, KMeansConfig(k=3, seed=1), "init_method",
                                 ["random", "kmeans++", "maximin"])
    rows = exp.to_rows()
    assert len(rows[0]) == len(exp.COLUMNS)
    assert [r[1] for r in rows] == ["random", "kmeans++", "maximin"]
    for row, run, ev in zip(rows, exp.runs, exp.evaluations):
        assert row[0] == run.run_id and row[6] == ev.wcss and row[8] == run.n_iter


def test_compare_rejects_bad_input(six_points):
    runner = ExperimentRunner()
    cfg = KMeansConfig(k=2, seed=0)
    with pytest.raises(InvalidConfigError):
        runner.run(six_points, cfg, "k", [2])
    with pytest.raises(InvalidConfigError):
        runner.run(six_points, cfg, "k", [2, 2])
    with pytest.raises(InvalidConfigError):
        runner.run(six_points, cfg, "prepared_dataset", [1, 2])
    with pytest.raises(InvalidConfigError):
        runner.run(six_points, cfg, "init_method", ["random", "abc"])


def test_controller_can_sample_silhouette(three_blobs):
    full = create_clustering_controller(DictResultRepository())
    sampled = create_clustering_controller(DictResultRepository(), silhouette_sample_size=60)
    for c in (full, sampled):
        c.set_dataset(three_blobs)
        c.configure(k=3, seed=0)
        c.run()
    a, b = full.evaluate().silhouette, sampled.evaluate().silhouette
    assert a != b and abs(a - b) < 0.05
