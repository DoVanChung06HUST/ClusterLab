"""Kiểm thử n_init: nhiều lần khởi tạo, giữ lần có WCSS nhỏ nhất."""

import numpy as np
import pytest

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.controllers import create_clustering_controller
from clusterlab.business.evaluation import ExperimentRunner
from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models import KMeansConfig, PreparedDataset
from tests.conftest import DictResultRepository, make_blobs


@pytest.fixture
def five_blobs() -> PreparedDataset:
    # 5 cụm tách rời: khởi tạo ngẫu nhiên dễ kẹt cực tiểu địa phương
    centers = [[0, 0], [10, 0], [0, 10], [10, 10], [5, 20]]
    return PreparedDataset.from_array(make_blobs(centers, n_per_center=30, spread=0.6))


class Recorder:
    def __init__(self):
        self.iterations = []

    def on_iteration(self, snapshot):
        self.iterations.append(snapshot.iteration)


@pytest.mark.parametrize("bad", [0, -1, 1.5, True, 101])
def test_n_init_invalid(bad):
    with pytest.raises(InvalidConfigError):
        KMeansConfig(k=2, n_init=bad)


def test_n_init_one_matches_previous_behaviour(three_blobs):
    engine = KMeansEngine()
    a = engine.fit(three_blobs, KMeansConfig(k=3, init_method="random", seed=7))
    b = engine.fit(three_blobs, KMeansConfig(k=3, init_method="random", seed=7, n_init=1))
    np.testing.assert_array_equal(a.labels, b.labels)
    assert a.trial_wcss == () and b.best_trial == 0


def test_n_init_keeps_lowest_wcss(five_blobs):
    engine = KMeansEngine()
    result = engine.fit(five_blobs, KMeansConfig(k=5, init_method="random", seed=0, n_init=10))
    assert len(result.trial_wcss) == 10
    assert result.wcss == pytest.approx(min(result.trial_wcss))
    assert result.trial_wcss[result.best_trial] == pytest.approx(result.wcss)
    # Lần 0 trùng với chạy n_init = 1 cùng seed
    single = engine.fit(five_blobs, KMeansConfig(k=5, init_method="random", seed=0))
    assert result.trial_wcss[0] == pytest.approx(single.wcss)
    assert result.wcss <= single.wcss + 1e-9


def test_n_init_reproducible_with_seed(five_blobs):
    engine = KMeansEngine()
    cfg = KMeansConfig(k=5, init_method="random", seed=3, n_init=6)
    a, b = engine.fit(five_blobs, cfg), engine.fit(five_blobs, cfg)
    assert a.trial_wcss == b.trial_wcss
    np.testing.assert_array_equal(a.labels, b.labels)


def test_n_init_observer_gets_only_best_history(five_blobs):
    engine = KMeansEngine()
    rec = Recorder()
    engine.subscribe(rec)
    result = engine.fit(five_blobs, KMeansConfig(k=5, init_method="random", seed=0, n_init=5))
    assert rec.iterations == [s.iteration for s in result.history]


def test_controller_and_experiment_accept_n_init(five_blobs):
    controller = create_clustering_controller(DictResultRepository())
    controller.set_dataset(five_blobs)
    config = controller.configure(k=5, init_method="random", seed=0, n_init=4)
    assert config.n_init == 4
    assert len(controller.run().trial_wcss) == 4

    exp = ExperimentRunner().run(five_blobs, config, "n_init", [1, 10])
    assert exp.runs[1].wcss <= exp.runs[0].wcss + 1e-9
