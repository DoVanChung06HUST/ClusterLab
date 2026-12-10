from clusterlab.business.clustering.initialization.kmeans_plus_plus_initializer import (
    KMeansPlusPlusInitializer,
)
from clusterlab.business.clustering.initialization.maximin_initializer import MaximinInitializer
from clusterlab.business.clustering.initialization.random_initializer import RandomInitializer
from clusterlab.shared.interfaces import CentroidInitializer
from clusterlab.shared.models import INIT_KMEANS_PLUS_PLUS, INIT_MAXIMIN, INIT_RANDOM


def default_initializers() -> dict[str, CentroidInitializer]:
    """Bảng tên phương pháp -> chiến lược, dùng khi tạo KMeansEngine."""
    return {
        INIT_RANDOM: RandomInitializer(),
        INIT_KMEANS_PLUS_PLUS: KMeansPlusPlusInitializer(),
        INIT_MAXIMIN: MaximinInitializer(),
    }


__all__ = [
    "KMeansPlusPlusInitializer", "MaximinInitializer", "RandomInitializer", "default_initializers",
]
