"""Input validation for the public functions.

Each check raises a `ValueError` whose message names the argument and says
what was expected. The checks return their input as an array where the
caller goes on to use it.
"""

import math
from typing import Any

import numpy as np
from numpy.typing import NDArray


def _real_array(value: Any, name: str) -> NDArray[Any]:
    """Return `value` as a real-valued numeric array, or raise."""
    arr = np.asarray(value)
    if not (
        np.issubdtype(arr.dtype, np.integer)
        or np.issubdtype(arr.dtype, np.floating)
    ):
        raise ValueError(f"{name} must be real-valued, got dtype {arr.dtype}")
    return arr


def data_panel(
    data: Any, name: str = "data", ndims: tuple[int, ...] = (1, 2)
) -> NDArray[Any]:
    """Check a data panel: allowed ndim, finite, at least 2 records."""
    arr = _real_array(data, name)
    if arr.ndim not in ndims:
        allowed = " or ".join(f"{d}-D" for d in ndims)
        raise ValueError(f"{name} must be {allowed}, got {arr.ndim}-D")
    if arr.shape[0] < 2:
        raise ValueError(
            f"{name} must have at least 2 records (rows), got {arr.shape[0]}"
        )
    if arr.ndim == 2 and arr.shape[1] < 1:
        raise ValueError(f"{name} must have at least 1 column, got 0")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must be finite (no nan or inf)")
    return arr


def n_columns(data: NDArray[Any]) -> int:
    """Return the column count N of a validated panel; 1 for 1-D data."""
    return 1 if data.ndim == 1 else int(data.shape[1])


def location(loc: Any, n_dim: int) -> NDArray[Any]:
    """Check that `loc` is a finite scalar or has length `n_dim` (N)."""
    arr = _real_array(loc, "loc")
    if not (arr.ndim == 0 or arr.shape == (n_dim,)):
        raise ValueError(
            f"loc must be a scalar or have length N = {n_dim}, "
            f"got shape {arr.shape}"
        )
    if not np.all(np.isfinite(arr)):
        raise ValueError("loc must be finite (no nan or inf)")
    return arr


def scatter_matrix(scatter: Any, data_ndim: int, n_dim: int) -> NDArray[Any]:
    """Check `scatter`: a positive scalar for 1-D data, else N x N SPD."""
    arr = _real_array(scatter, "scatter")
    if data_ndim == 1:
        if arr.ndim != 0:
            raise ValueError(
                f"scatter must be a scalar for 1-D data, got shape {arr.shape}"
            )
        if not (np.isfinite(arr) and arr > 0):
            raise ValueError(f"scatter must be positive and finite, got {arr}")
        return arr
    if arr.shape != (n_dim, n_dim):
        raise ValueError(
            f"scatter must be an N x N matrix with N = {n_dim}, "
            f"got shape {arr.shape}"
        )
    if not np.all(np.isfinite(arr)):
        raise ValueError("scatter must be finite (no nan or inf)")
    if not np.allclose(arr, arr.T):
        raise ValueError("scatter must be symmetric")
    try:
        np.linalg.cholesky(arr)
    except np.linalg.LinAlgError:
        raise ValueError("scatter must be positive-definite") from None
    return arr


def covariance(covariance_mtx: Any) -> NDArray[Any]:
    """Check that `covariance_mtx` is square, finite, positive diagonal."""
    arr = _real_array(covariance_mtx, "covariance_mtx")
    if arr.ndim != 2 or arr.shape[0] != arr.shape[1] or arr.shape[0] < 1:
        raise ValueError(
            f"covariance_mtx must be a square N x N matrix, got shape "
            f"{arr.shape}"
        )
    if not np.all(np.isfinite(arr)):
        raise ValueError("covariance_mtx must be finite (no nan or inf)")
    if not np.all(np.diag(arr) > 0):
        raise ValueError("covariance_mtx must have a positive diagonal")
    return arr


def weight_vector(weights: Any, n_records: int) -> NDArray[Any]:
    """Check that `weights` has length J and is positive and finite."""
    arr = _real_array(weights, "weights")
    if arr.shape != (n_records,):
        raise ValueError(
            f"weights must have length J = {n_records}, got shape {arr.shape}"
        )
    if not np.all(np.isfinite(arr)):
        raise ValueError("weights must be finite (no nan or inf)")
    if not np.all(arr > 0):
        raise ValueError("weights must be positive")
    return arr


def _real_scalar(value: Any, name: str) -> float:
    """Return `value` as a float, or raise if it is not a real scalar."""
    if isinstance(value, bool) or np.ndim(value) != 0:
        raise ValueError(f"{name} must be a real scalar, got {value!r}")
    try:
        return float(value)
    except (TypeError, ValueError):
        msg = f"{name} must be a real scalar, got {value!r}"
        raise ValueError(msg) from None


def positive(value: Any, name: str, allow_inf: bool = False) -> float:
    """Check that `value` is a scalar > 0; finite unless `allow_inf`."""
    x = _real_scalar(value, name)
    if not x > 0 or (math.isinf(x) and not allow_inf):
        expected = "> 0 (np.inf allowed)" if allow_inf else "finite and > 0"
        raise ValueError(f"{name} must be {expected}, got {value!r}")
    return x


def open_interval(value: Any, name: str, low: float, high: float) -> float:
    """Check that `value` is a scalar with low < value < high."""
    x = _real_scalar(value, name)
    if not low < x < high:
        raise ValueError(
            f"{name} must satisfy {low} < {name} < {high}, got {x}"
        )
    return x


def greater_than(value: Any, name: str, low: float) -> float:
    """Check that `value` is a finite scalar > `low`."""
    x = _real_scalar(value, name)
    if not (math.isfinite(x) and x > low):
        raise ValueError(f"{name} must be finite and > {low}, got {x}")
    return x


def finite_positive_array(value: Any, name: str) -> NDArray[Any]:
    """Check that `value` is a scalar or array of finite values > 0."""
    arr = _real_array(value, name)
    if not (np.all(np.isfinite(arr)) and np.all(arr > 0)):
        raise ValueError(f"{name} must be finite and > 0")
    return arr


def finite_array(value: Any, name: str) -> NDArray[Any]:
    """Check that `value` is a scalar or array of finite values."""
    arr = _real_array(value, name)
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must be finite (no nan or inf)")
    return arr


def broadcastable(data: NDArray[Any], value: NDArray[Any], name: str) -> None:
    """Check that `value` broadcasts against `data` without growing it."""
    try:
        shape = np.broadcast_shapes(data.shape, value.shape)
    except ValueError:
        shape = None
    if shape != data.shape:
        raise ValueError(
            f"{name} of shape {value.shape} does not broadcast against "
            f"data of shape {data.shape}"
        )
