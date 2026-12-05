"""Shared reproducibility helpers used across notebooks."""

import os
import random

import numpy as np


def set_seed(seed: int) -> None:
    """Seeds every source of randomness this project's notebooks rely on.

    Covers Python's own `random` module, NumPy's global RNG (used directly, and by
    scikit-learn when no estimator-level `random_state` is given), and
    `PYTHONHASHSEED` (so hash-based iteration order, e.g. over sets, is stable across
    runs within the same process).
    """
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
