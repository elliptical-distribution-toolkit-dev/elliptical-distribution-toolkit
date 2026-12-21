"""Result types and named array types of the public API.

Multi-value results are frozen, keyword-only dataclasses whose fields are
read by name, so that fields can be added in later releases without
breaking callers. The named array types document the array shapes in the
public signatures: J is the number of records (rows) and N the number of
dimensions (columns).
"""

from dataclasses import dataclass
from typing import TypeAlias

import numpy as np
from numpy.typing import NDArray

# define API exposure
__all__ = [
    "DataPanel",
    "Location",
    "ScatterMatrix",
    "CorrelationMatrix",
    "WeightVector",
    "DistanceVector",
    "CorrelationDecomposition",
    "CenteredStudentTFit",
    "EllipticalStudentTFit",
]


# -----------------------------------------------------------------------------
# Named array types
# -----------------------------------------------------------------------------

DataPanel: TypeAlias = NDArray[np.floating]
"""Panel of data of shape (J, N), or (J,) for 1-D data: records in rows."""

Location: TypeAlias = NDArray[np.floating]
"""Location vector of shape (N,)."""

ScatterMatrix: TypeAlias = NDArray[np.floating]
"""Symmetric, positive-definite scatter or covariance matrix, shape (N, N)."""

CorrelationMatrix: TypeAlias = NDArray[np.floating]
"""Symmetric correlation matrix with a unit diagonal, shape (N, N)."""

WeightVector: TypeAlias = NDArray[np.floating]
"""Positive weights of the records, shape (J,)."""

DistanceVector: TypeAlias = NDArray[np.floating]
"""Squared Mahalanobis distances of the records, shape (J,)."""


# -----------------------------------------------------------------------------
# Results
# -----------------------------------------------------------------------------


@dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class CorrelationDecomposition:
    """Result of `covariance_to_correlation`.

    The instance is frozen and built by keyword only; it has no tuple
    behaviour, so fields are read by name. Equality is identity, because a
    field-wise ``==`` on arrays is ambiguous.

    Attributes
    ----------
    correlation_mtx : numpy.ndarray, shape (N, N)
        Correlation matrix.
    std_devs : numpy.ndarray, shape (N,)
        Standard deviations, the square roots of the diagonal of the
        covariance matrix.

    See Also
    --------
    elliptical_distribution_toolkit.covariance_to_correlation : Produce a
        `CorrelationDecomposition`.

    Examples
    --------
    >>> import numpy as np
    >>> from elliptical_distribution_toolkit import CorrelationDecomposition
    >>> result = CorrelationDecomposition(
    ...     correlation_mtx=np.eye(2), std_devs=np.array([2.0, 1.0])
    ... )
    >>> result.std_devs
    array([2., 1.])
    """

    correlation_mtx: CorrelationMatrix
    std_devs: NDArray[np.floating]


@dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class CenteredStudentTFit:
    """Result of `uv_studentt_centered_fit`: St(nu, 0, disp) fitted to data.

    The instance is frozen and built by keyword only; it has no tuple
    behaviour, so fields are read by name.

    Attributes
    ----------
    nu : float
        Fitted degrees of freedom, at most the cap `nu_max`.
    disp : float
        Fitted dispersion (scale).
    nu_capped : bool
        True when the maximum-likelihood degrees of freedom exceeded
        `nu_max` and `nu` holds the cap.

    See Also
    --------
    elliptical_distribution_toolkit.uv_studentt_centered_fit : Produce a
        `CenteredStudentTFit`.

    Examples
    --------
    >>> from elliptical_distribution_toolkit import CenteredStudentTFit
    >>> fit = CenteredStudentTFit(nu=4.9, disp=2.0, nu_capped=False)
    >>> fit.nu, fit.nu_capped
    (4.9, False)
    """

    nu: float
    disp: float
    nu_capped: bool


# noinspection SpellCheckingInspection
@dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class EllipticalStudentTFit:
    """Result of `mv_studentt_elliptical_fit`: St(df, loc_hat, scatter_hat).

    The instance is frozen and built by keyword only; it has no tuple
    behaviour, so fields are read by name. Equality is identity, because a
    field-wise ``==`` on arrays is ambiguous. With `df` the result
    describes the fitted distribution by itself.

    Attributes
    ----------
    loc_hat : numpy.ndarray, shape (N,)
        Location estimate.
    scatter_hat : numpy.ndarray, shape (N, N)
        Scatter-matrix estimate.
    weights : numpy.ndarray, shape (J,)
        Weights of the data records.
    n_iter : int
        Iteration count to convergence.
    df : float
        Degrees of freedom the fit used, as passed.

    See Also
    --------
    elliptical_distribution_toolkit.mv_studentt_elliptical_fit : Produce an
        `EllipticalStudentTFit`.
    elliptical_distribution_toolkit.point_weights_tdist_parametric : Weights
        of new data under the fitted distribution.

    Examples
    --------
    >>> import numpy as np
    >>> from elliptical_distribution_toolkit import EllipticalStudentTFit
    >>> fit = EllipticalStudentTFit(
    ...     loc_hat=np.zeros(2),
    ...     scatter_hat=np.eye(2),
    ...     weights=np.ones(3),
    ...     n_iter=7,
    ...     df=4.0,
    ... )
    >>> fit.n_iter, fit.df
    (7, 4.0)
    """

    loc_hat: Location
    scatter_hat: ScatterMatrix
    weights: WeightVector
    n_iter: int
    df: float
