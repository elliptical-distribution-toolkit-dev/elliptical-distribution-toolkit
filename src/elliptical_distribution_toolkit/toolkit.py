"""Implementation of the elliptical-distribution-toolkit functions.

Every public function lives in this module and is re-exported by the
package. Array inputs are NumPy arrays with records in rows (J x N panels:
J records, N dimensions); the docstrings give each function's shapes,
formulas and a runnable example.
"""

import numpy as np
import scipy.optimize
import scipy.special
import scipy.stats
from numpy.typing import NDArray

from . import _validate
from .types import (
    CenteredStudentTFit,
    CorrelationDecomposition,
    DataPanel,
    DistanceVector,
    EllipticalStudentTFit,
    Location,
    ScatterMatrix,
    WeightVector,
)


def infer_data_dimension(data: DataPanel) -> int:
    """Infer the dimension of a data panel.

    For a J x N panel of data, J is the number of records and N the number
    of dimensions. ``data.ndim`` counts array axes, not data dimensions (for
    example ``np.eye(3).ndim`` is 2, not 3). Since (J x N) versus (N x J)
    cannot be enforced at the API level, J >= N is assumed and N is inferred
    to be the smaller of the two shape values.

    Parameters
    ----------
    data : ndarray, shape (J, N) or (J,)
        Panel of data: J records (rows), N dimensions (columns).

    Returns
    -------
    int
        Inferred dimension N of `data`; 1 for 1-D input.

    Raises
    ------
    ValueError
        If `data` is not 1-D or 2-D, is not finite, or has fewer than 2
        records.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> ell_tk.infer_data_dimension(np.zeros((100, 3)))
    3
    >>> ell_tk.infer_data_dimension(np.zeros(100))
    1
    """
    return _infer_data_dimension(_validate.data_panel(data))


def _infer_data_dimension(data: DataPanel) -> int:
    """Infer N from a validated panel; see `infer_data_dimension`."""
    return 1 if data.ndim == 1 else min(data.shape)


# noinspection PyPep8Naming
def covariance_to_correlation(
    covariance_mtx: ScatterMatrix,
) -> CorrelationDecomposition:
    r"""Convert a covariance matrix into a correlation matrix.

    Parameters
    ----------
    covariance_mtx : ndarray, shape (N, N)
        Square, positive-definite covariance (or scatter) matrix.

    Returns
    -------
    CorrelationDecomposition
        With fields:

        correlation_mtx : ndarray, shape (N, N)
            Square, positive-definite correlation matrix.
        std_devs : ndarray, shape (N,)
            Standard deviations, the square roots of the diagonal of
            `covariance_mtx`.

    Raises
    ------
    ValueError
        If `covariance_mtx` is not a square, finite matrix with a positive
        diagonal.

    Notes
    -----
    With :math:`D = \operatorname{diag}(\sigma)` and
    :math:`\sigma_i = \sqrt{\Sigma_{ii}}`,

    .. math:: R = D^{-1} \Sigma D^{-1}.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> cov = np.array([[4.0, -1.2], [-1.2, 1.0]])
    >>> result = ell_tk.covariance_to_correlation(cov)
    >>> print(np.round(result.correlation_mtx, 4))
    [[ 1.  -0.6]
     [-0.6  1. ]]
    >>> print(np.round(result.std_devs, 4))
    [2. 1.]
    """
    covariance_mtx = _validate.covariance(covariance_mtx)

    # compute normalizing matrix
    std_devs = np.sqrt(np.diag(covariance_mtx))
    S = np.outer(std_devs, std_devs)
    S_inv = 1.0 / S

    # normalize cov to corr
    correlation_mtx = covariance_mtx * S_inv

    # return
    return CorrelationDecomposition(
        correlation_mtx=correlation_mtx, std_devs=std_devs
    )


def t_distribution_samplecount_loss_factor(df_target: float) -> float:
    """Interpolate the Student-t sample-count loss factor from a lookup table.

    The loss factor is the multiple of the Gaussian sample count needed to
    reach the same variance-of-variance bounds under a Student-t
    distribution with `df_target` degrees of freedom. Values are tabulated
    for df in [3, 100] and linearly interpolated; outside that range the
    end values (66 and 1) are returned.

    Parameters
    ----------
    df_target : float
        Shape parameter (degrees of freedom) for which to return the loss
        factor.

    Returns
    -------
    float
        The associated loss factor.

    Raises
    ------
    ValueError
        If `df_target` is not a scalar > 0 (``np.inf`` is allowed).

    See Also
    --------
    minimum_sample_count_for_statistical_variance_bounds

    Examples
    --------
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> print(f"{ell_tk.t_distribution_samplecount_loss_factor(4.0):.4f}")
    8.7000
    >>> print(f"{ell_tk.t_distribution_samplecount_loss_factor(4.6):.4f}")
    4.7400
    """
    df_target = _validate.positive(df_target, "df_target", allow_inf=True)

    # precomputed loss values as a function of df
    tabulated_loss_factors = np.array(
        [
            [3, 66],
            [3.25, 34],
            [3.5, 19],
            [3.75, 12],
            [4, 8.7],
            [4.25, 6.3],
            [4.5, 5.1],
            [4.75, 4.2],
            [5, 3.5],
            [5.5, 2.9],
            [6, 2.4],
            [6.5, 2.2],
            [7, 2],
            [7.5, 1.9],
            [8, 1.8],
            [8.5, 1.7],
            [9, 1.6],
            [9.5, 1.5],
            [10, 1.5],
            [11, 1.4],
            [12, 1.4],
            [13, 1.4],
            [14, 1.3],
            [15, 1.3],
            [16, 1.2],
            [17, 1.2],
            [18, 1.2],
            [19, 1.2],
            [20, 1.2],
            [25, 1.1],
            [30, 1.1],
            [40, 1.1],
            [50, 1.1],
            [60, 1.1],
            [70, 1],
            [80, 1],
            [90, 1],
            [100, 1],
        ]
    )

    # return interpolated value
    return float(
        np.interp(
            df_target,
            tabulated_loss_factors[:, 0],
            tabulated_loss_factors[:, 1],
        )
    )


def minimum_sample_count_for_statistical_variance_bounds(
    variance_deviation_bound: float,
    variance_quantile_bound: float,
    df: float | None = None,
) -> int:
    r"""Compute the minimum sample count that bounds the sample variance.

    Finds the smallest sample count n for which the ratio of sample to
    theoretical variance stays below `variance_deviation_bound` with
    probability `variance_quantile_bound`. The count is solved for the
    Gaussian case and, when `df` is given, scaled by the Student-t loss
    factor.

    Parameters
    ----------
    variance_deviation_bound : float
        Ratio of sample to theoretical variance, for example 1.05.
    variance_quantile_bound : float
        High-side quantile of the variance-of-variance distribution, for
        example 0.9.
    df : float or None, optional
        Student-t degrees of freedom, > 0 (``np.inf`` allowed). The
        default, None, is the Gaussian case.

    Returns
    -------
    int
        Minimum sample count that achieves the statistical bounds.

    Raises
    ------
    ValueError
        If `variance_deviation_bound` is not finite and > 1, if
        `variance_quantile_bound` is not in (0, 1), if `df` is given and is
        not > 0, or if no sample count in [11, 100001] meets the bounds.

    See Also
    --------
    t_distribution_samplecount_loss_factor

    Notes
    -----
    For Gaussian data, :math:`(n - 1) s^2 / \sigma^2 \sim \chi^2_{n-1}`.
    With :math:`b` the deviation bound and :math:`q` the quantile bound,
    :math:`n - 1` is the root, on [10, 1e5], of

    .. math:: \frac{n - 1}{\chi^2_{n-1}(1 - q)} - b = 0,

    where :math:`\chi^2_{n-1}(p)` is the chi-squared quantile function. The
    Student-t count is :math:`\operatorname{round}(\lambda(\nu)\, n)`, with
    :math:`\lambda` from `t_distribution_samplecount_loss_factor`.

    Examples
    --------
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> f = ell_tk.minimum_sample_count_for_statistical_variance_bounds
    >>> print(f(1.05, 0.9))
    1431
    >>> print(f(1.05, 0.9, df=5))
    5008
    """
    variance_deviation_bound = _validate.greater_than(
        variance_deviation_bound, "variance_deviation_bound", 1.0
    )
    variance_quantile_bound = _validate.open_interval(
        variance_quantile_bound, "variance_quantile_bound", 0.0, 1.0
    )
    if df is not None:
        df = _validate.positive(df, "df", allow_inf=True)

    # Gaussian target function
    def f(n_minus_one: float) -> float:
        return (
            n_minus_one
            / scipy.stats.chi2.ppf(1 - variance_quantile_bound, df=n_minus_one)
            - variance_deviation_bound
        )

    # try to solve for the Gaussian model
    n_lower_bound = 10
    n_upper_bound = 1e5
    try:
        n_minus_one_est = scipy.optimize.brentq(f, n_lower_bound, n_upper_bound)
    except (ValueError, RuntimeError):
        # ValueError: no sign change on the bracket; RuntimeError: no
        # convergence
        raise ValueError(
            "no sample count in [11, 100001] meets the bounds"
        ) from None
    sample_count = int(np.round(n_minus_one_est)) + 1

    # adjust for df-dependent loss factor assoc'd with the t distribution
    if df is not None:
        loss_factor = t_distribution_samplecount_loss_factor(df)
        sample_count = int(np.round(loss_factor * sample_count))

    # return
    return sample_count


def z_score(
    data: DataPanel,
    loc: float | NDArray[np.floating],
    disp: float | NDArray[np.floating],
) -> NDArray[np.floating]:
    r"""Compute the z-score of `data` with respect to (`loc`, `disp`).

    Parameters
    ----------
    data : ndarray, shape (J,) or (J, N)
        Array of data.
    loc : float or ndarray
        Location parameter; broadcast against `data`.
    disp : float or ndarray
        Dispersion parameter, > 0; broadcast against `data`.

    Returns
    -------
    ndarray, shape (J,)
        Signed Euclidean distance of the data from `loc`, in units of
        `disp`.

    Raises
    ------
    ValueError
        If `data` is not 1-D or 2-D, is not finite, or has fewer than 2
        records; if `loc` is not finite; if `disp` is not finite and > 0;
        or if `loc` or `disp` does not broadcast against `data`.

    See Also
    --------
    mahal_explicit : Squared distance for multivariate data.

    Notes
    -----
    .. math:: z = \frac{x - \mathrm{loc}}{\mathrm{disp}}

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> print(np.round(ell_tk.z_score(np.array([1.0, 2.0, 3.0]), 2.0, 0.5), 4))
    [-2.  0.  2.]
    """
    data = _validate.data_panel(data)
    loc = _validate.finite_array(loc, "loc")
    _validate.broadcastable(data, loc, "loc")
    disp = _validate.finite_positive_array(disp, "disp")
    _validate.broadcastable(data, disp, "disp")

    return _z_score(data, loc, disp)


def _z_score(
    data: DataPanel,
    loc: float | NDArray[np.floating],
    disp: float | NDArray[np.floating],
) -> NDArray[np.floating]:
    """Compute the z-score of validated inputs; see `z_score`."""
    data_centered = data - loc
    return data_centered / disp


# noinspection SpellCheckingInspection,PyPep8Naming
def point_weights_tdist_parametric(
    data: DataPanel,
    df: float,
    loc: float | Location,
    scatter: float | ScatterMatrix,
) -> WeightVector:
    r"""Compute the weights of `data` under a Student-t distribution.

    The location and scatter are given, not estimated.

    Parameters
    ----------
    data : ndarray, shape (J, N) or (J,)
        Panel of data: J records (rows), N dimensions (columns).
    df : float
        Shape parameter (degrees of freedom), > 0. Use ``np.inf`` for the
        Gaussian case.
    loc : float or ndarray, shape (N,)
        Location parameter: scalar, or 1 x N array.
    scatter : float or ndarray, shape (N, N)
        Square of the dispersion parameter: positive scalar for 1-D data,
        else N x N symmetric positive-definite matrix.

    Returns
    -------
    ndarray, shape (J,)
        Weights associated with the `data` points.

    Raises
    ------
    ValueError
        If `data` is not 1-D or 2-D, is not finite, or has fewer than 2
        records; if `df` is not > 0; if `loc` is neither a scalar nor of
        length N; or if `scatter` is not a positive scalar (1-D data) or
        an N x N symmetric positive-definite matrix.

    See Also
    --------
    mahal_explicit : The squared distances the weights are built from.
    mv_studentt_elliptical_fit : Estimates loc, scatter and these weights.

    Notes
    -----
    With :math:`\mathrm{Ma}^2_j` the squared Mahalanobis distance of record
    :math:`j` and :math:`N` the data dimension,

    .. math:: w_j = \frac{\nu + N}{\nu + \mathrm{Ma}^2_j},

    and :math:`w_j = 1` in the Gaussian limit :math:`\nu = \infty`.

    References: Meucci, ch. 4, *Risk and Asset Allocation*, Springer, 2007.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> data = np.array([[0.0, 0.0], [3.0, 0.0], [0.0, 6.0]])
    >>> scatter = np.array([[1.0, 0.0], [0.0, 4.0]])
    >>> f = ell_tk.point_weights_tdist_parametric
    >>> print(np.round(f(data, 4.0, np.zeros(2), scatter), 4))
    [1.5    0.4615 0.4615]
    """
    data = _validate.data_panel(data)
    df = _validate.positive(df, "df", allow_inf=True)
    n_cols = _validate.n_columns(data)
    loc = _validate.location(loc, n_cols)
    scatter = _validate.scatter_matrix(scatter, data.ndim, n_cols)

    return _point_weights_tdist_parametric(data, df, loc, scatter)


# noinspection PyPep8Naming
def _point_weights_tdist_parametric(
    data: DataPanel,
    df: float,
    loc: float | Location,
    scatter: float | ScatterMatrix,
) -> WeightVector:
    """Compute weights from validated inputs.

    See `point_weights_tdist_parametric`.
    """
    # branch on distribution
    if np.isinf(df):
        # normal case
        n_records = max(data.shape)
        weights = np.ones(n_records)

    else:
        # t-dist case
        Ma2 = _mahal_explicit(data, loc, scatter)
        n_dim = _infer_data_dimension(data)
        weights = (df + n_dim) / (df + Ma2)

    return weights


# noinspection PyPep8Naming
def mahal_explicit(
    data: DataPanel,
    loc: float | Location,
    scatter: float | ScatterMatrix,
) -> DistanceVector:
    r"""Compute squared Mahalanobis distances given explicit parameters.

    The function is called explicit because `loc` and `scatter` are inputs,
    not estimates from `data`. For 1-D data the squared z-score, with
    dispersion ``sqrt(scatter)``, is returned.

    Parameters
    ----------
    data : ndarray, shape (J, N) or (J,)
        Panel of data: J records (rows), N dimensions (columns).
    loc : float or ndarray, shape (N,)
        Location of the data ellipse.
    scatter : float or ndarray, shape (N, N)
        Symmetric positive-definite scatter matrix; a positive scalar
        variance for 1-D data.

    Returns
    -------
    ndarray, shape (J,)
        Squared Mahalanobis distances of the data points.

    Raises
    ------
    ValueError
        If `data` is not 1-D or 2-D, is not finite, or has fewer than 2
        records; if `loc` is neither a scalar nor of length N; or if
        `scatter` is not a positive scalar (1-D data) or an N x N
        symmetric positive-definite matrix.

    See Also
    --------
    mahal_estimated : Distances with loc and scatter estimated from data.
    z_score : The 1-D case.

    Notes
    -----
    For record :math:`x_j` the squared distance is

    .. math:: \mathrm{Ma}^2_j = (x_j - \mu)^\top S^{-1} (x_j - \mu).

    Rather than forming :math:`S^{-1}`, the function factors
    :math:`S = L L^\top` (Cholesky), solves
    :math:`U = \left(L^{-1} (X - \mu)^\top\right)^\top` and returns the row
    sums of :math:`U^2`, which is O(J) in the record count.

    References: Meucci, ch. 4, *Risk and Asset Allocation*, Springer, 2007.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> data = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    >>> scatter = np.array([[1.0, 0.5], [0.5, 2.0]])
    >>> ma2 = ell_tk.mahal_explicit(data, np.zeros(2), scatter)
    >>> print(np.round(ma2, 4))
    [1.1429 0.5714 1.1429]
    """
    data = _validate.data_panel(data)
    n_cols = _validate.n_columns(data)
    loc = _validate.location(loc, n_cols)
    scatter = _validate.scatter_matrix(scatter, data.ndim, n_cols)

    return _mahal_explicit(data, loc, scatter)


# noinspection PyPep8Naming
def _mahal_explicit(
    data: DataPanel,
    loc: float | Location,
    scatter: float | ScatterMatrix,
) -> DistanceVector:
    """Compute distances from validated inputs; see `mahal_explicit`."""
    # branch on ndim
    if data.ndim == 1:
        return _z_score(data, loc, np.sqrt(scatter)) ** 2

    # center the data
    data_centered = data - loc

    # scale the centered data by L from the Cholesky factorization of `scatter`
    l_scatter = np.linalg.cholesky(scatter)
    isotropic_pts = np.linalg.solve(l_scatter, data_centered.T).T

    # return squared Euclidian distances of the centered, isotropic pts
    return np.sum(isotropic_pts**2, axis=1)


# noinspection PyPep8Naming
def mahal_estimated(
    data: DataPanel,
    weights: WeightVector,
) -> DistanceVector:
    r"""Compute squared Mahalanobis distances with estimated parameters.

    Location and scatter are estimated from `data` using `weights`.

    The distance is invariant to a scalar scaling of `data`
    (``data -> c * data`` leaves the distances unchanged) and scales
    inversely with a scalar scaling of `weights`
    (``weights -> c * weights`` gives ``Ma2 -> Ma2 / c``).

    Parameters
    ----------
    data : ndarray, shape (J, N)
        Panel of data: J records (rows), N dimensions (columns).
    weights : ndarray, shape (J,)
        Positive weight of each record.

    Returns
    -------
    ndarray, shape (J,)
        Squared Mahalanobis distances of the data points.

    Raises
    ------
    ValueError
        If `data` is not 2-D, is not finite, or has fewer than 2 records;
        or if `weights` is not of length J, finite and positive.

    See Also
    --------
    mahal_explicit : Distances with loc and scatter given.
    mv_studentt_elliptical_fit : Iterates this function to a fixed point.

    Notes
    -----
    The location estimate is
    :math:`\hat\mu = \sum_j w_j x_j / \sum_j w_j`. The scatter estimate is
    never formed: with the QR factorization
    :math:`\sqrt{w} \odot (X - \hat\mu) = Q R` and
    :math:`\tilde R = R / \sqrt{J - 1}`, so that
    :math:`\hat S = \tilde R^\top \tilde R`, the distances are

    .. math::
        \mathrm{Ma}^2_j = \left\| \tilde R^{-\top} (x_j - \hat\mu) \right\|^2.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> data = np.random.default_rng(0).standard_normal((500, 3))
    >>> ma2 = ell_tk.mahal_estimated(data, np.ones(500))
    >>> ma2.shape
    (500,)
    >>> print(f"{ma2.mean():.4f}")  # N (J - 1) / J for unit weights
    2.9940
    """
    data = _validate.data_panel(data, ndims=(2,))
    weights = _validate.weight_vector(weights, data.shape[0])

    return _mahal_estimated(data, weights)


# noinspection PyPep8Naming
def _mahal_estimated(
    data: DataPanel,
    weights: WeightVector,
) -> DistanceVector:
    """Compute distances from validated inputs; see `mahal_estimated`."""
    # location estimate
    loc_hat = weights.T.dot(data) / np.sum(weights)

    # compute QR and construct V from centered data
    n_records = max(data.shape)
    data_centered = data - loc_hat
    data_weighted_centered = np.sqrt(weights)[:, np.newaxis] * data_centered
    r_tilde = np.linalg.qr(data_weighted_centered, mode="r") / np.sqrt(
        n_records - 1
    )

    # compute isotropic points
    isotropic_pts = np.linalg.solve(r_tilde.T, data_centered.T).T

    # return squared Euclidian distances
    return np.sum(isotropic_pts**2, axis=1)


# noinspection SpellCheckingInspection,PyPep8Naming
def uv_studentt_centered_fit(
    data: DataPanel,
    nu_max: float = 265,
) -> CenteredStudentTFit:
    """Fit a centered univariate Student-t, St(nu, 0, disp), to data.

    The location is fixed at 0 and the fitted degrees of freedom are capped
    at `nu_max`. The default cap reflects that the cumulative Student-t
    distribution is indistinguishable from the Gaussian cumulative to within
    1% of the relative abscissa value at the p = 0.999 level.

    Parameters
    ----------
    data : ndarray, shape (J,)
        1-D array of data, centered on 0.
    nu_max : float, optional
        Cap on the fitted degrees of freedom, > 0. Default 265.

    Returns
    -------
    CenteredStudentTFit
        With fields:

        nu : float
            Fitted degrees of freedom, at most `nu_max`.
        disp : float
            Fitted dispersion (scale).
        nu_capped : bool
            True when the maximum-likelihood degrees of freedom exceeded
            `nu_max`, so that `nu` holds the cap.

    Raises
    ------
    ValueError
        If `data` is not 1-D, is not finite, or has fewer than 2 records;
        or if `nu_max` is not > 0.

    See Also
    --------
    studentt_to_gaussian_conversion : Maps St(nu, 0, disp) data to N(0, 1).
    scipy.stats.t.fit : The underlying maximum-likelihood fit.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> rng = np.random.default_rng(1)
    >>> data = 2.0 * rng.standard_t(5, 5000)
    >>> fit = ell_tk.uv_studentt_centered_fit(data)
    >>> print(f"{fit.nu:.1f} {fit.disp:.1f}", fit.nu_capped)
    4.9 2.0 False
    >>> fit = ell_tk.uv_studentt_centered_fit(rng.standard_normal(5000))
    >>> print(f"{fit.nu:.4f}", fit.nu_capped)  # Gaussian data reach the cap
    265.0000 True
    """
    data = _validate.data_panel(data, ndims=(1,))
    nu_max = _validate.positive(nu_max, "nu_max", allow_inf=True)

    nu, _, disp = scipy.stats.t.fit(data, floc=0)

    return CenteredStudentTFit(
        nu=float(min(nu, nu_max)),
        disp=float(disp),
        nu_capped=bool(nu > nu_max),
    )


# noinspection SpellCheckingInspection,PyPep8Naming
def mv_studentt_elliptical_fit(
    data: DataPanel,
    df: float,
    tol: float = 1e-6,
) -> EllipticalStudentTFit:
    r"""Estimate Student-t location and scatter robustly, given df.

    Solves the implicit maximum-likelihood equations (4.81)-(4.82) of
    Meucci (p. 191, 1st ed.) for the location and scatter of a multivariate
    Student-t distribution, given a J x N data panel and the degrees of
    freedom `df`. Once calibrated, the data are modelled as
    St(df, loc_hat, scatter_hat). The point weights of the records are
    returned as well.

    Parameters
    ----------
    data : ndarray, shape (J, N)
        Panel of data: J records (rows), N dimensions (columns).
    df : float
        Degrees of freedom of the multivariate Student-t distribution,
        finite and > 0.
    tol : float, optional
        Relative convergence tolerance on the weights, > 0. Default 1e-6.

    Returns
    -------
    EllipticalStudentTFit
        With fields:

        loc_hat : ndarray, shape (N,)
            Location estimate.
        scatter_hat : ndarray, shape (N, N)
            Scatter-matrix estimate.
        weights : ndarray, shape (J,)
            Weights of the data records.
        n_iter : int
            Iteration count to convergence.
        df : float
            `df`, as passed, so that the result describes
            St(df, loc_hat, scatter_hat) by itself.

    Raises
    ------
    ValueError
        If `data` is not 2-D, is not finite, or has fewer than 2 records;
        or if `df` or `tol` is not finite and > 0.

    See Also
    --------
    point_weights_tdist_parametric : The weights for given loc and scatter.
    mahal_estimated : The distance computed at each iteration.

    Notes
    -----
    Starting from :math:`w_j = 0.01`, the iteration alternates

    .. math::
        \hat\mu = \frac{\sum_j w_j x_j}{\sum_j w_j}, \qquad
        \hat S = \frac{1}{J - 1} \sum_j w_j (x_j - \hat\mu)
            (x_j - \hat\mu)^\top, \qquad
        w_j \leftarrow \frac{\nu + N}{\nu + \mathrm{Ma}^2_j},

    until the norm of the relative weight change, divided by J, is at most
    `tol`.

    References: Meucci, ch. 4, *Risk and Asset Allocation*, Springer, 2007.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> rng = np.random.default_rng(3)
    >>> chi = np.sqrt(rng.chisquare(4, size=(2000, 1)) / 4)
    >>> data = rng.standard_normal((2000, 2)) * [1.0, 1.5] / chi + [1.0, -1.0]
    >>> fit = ell_tk.mv_studentt_elliptical_fit(data, 4.0)
    >>> print(np.round(fit.loc_hat, 1), fit.weights.shape, fit.df)
    [ 1. -1.] (2000,) 4.0
    >>> w = ell_tk.point_weights_tdist_parametric(
    ...     data, fit.df, fit.loc_hat, fit.scatter_hat
    ... )
    >>> bool(np.allclose(w, fit.weights, atol=1e-3))
    True
    """
    data = _validate.data_panel(data, ndims=(2,))
    df = _validate.positive(df, "df")
    tol = _validate.positive(tol, "tol")

    # initialized weight vectors
    n_records = max(data.shape)
    n_dim = _infer_data_dimension(data)
    w_old = np.ones(n_records)
    w_new = w_old - 0.99

    # iteration over implicit equations until relative convergence in weight
    n_iter = 0
    while np.linalg.norm((w_new - w_old) / w_new) / n_records > tol:
        # compute Ma2
        Ma2 = _mahal_estimated(data, w_new)

        # revise weights
        w_old = w_new
        w_new = (df + n_dim) / (df + Ma2)

        # inc iter count
        n_iter += 1

    # compute loc-hat and scatter-hat
    loc_hat = w_new.T.dot(data) / np.sum(w_new)
    wc = np.sqrt(w_new)[:, np.newaxis] * (data - loc_hat)
    scatter_hat = wc.T.dot(wc) / (n_records - 1)

    # return estimates
    return EllipticalStudentTFit(
        loc_hat=loc_hat,
        scatter_hat=scatter_hat,
        weights=w_new,
        n_iter=n_iter,
        df=df,
    )


# noinspection SpellCheckingInspection
def studentt_to_gaussian_conversion(
    stt_data: DataPanel,
    nu: float,
    disp: float,
) -> NDArray[np.floating]:
    r"""Convert St(nu, 0, disp^2) data to N(0, 1).

    Each value is mapped through the Student-t cumulative distribution and
    then the inverse standard-normal cumulative distribution, so ranks are
    preserved.

    Parameters
    ----------
    stt_data : ndarray, shape (J,)
        Data distributed as St(nu, 0, disp^2).
    nu : float
        Degrees of freedom, > 0 (``np.inf`` allowed).
    disp : float
        Dispersion (scale), finite and > 0.

    Returns
    -------
    ndarray, shape (J,)
        Data distributed as N(0, 1).

    Raises
    ------
    ValueError
        If `stt_data` is not 1-D or 2-D, is not finite, or has fewer than
        2 records; if `nu` is not > 0; or if `disp` is not finite and > 0.

    See Also
    --------
    uv_studentt_centered_fit : Estimates `nu` and `disp`.

    Notes
    -----
    .. math:: z = \Phi^{-1}\left(F_\nu(x / \mathrm{disp})\right)

    where :math:`F_\nu` is the standard Student-t cumulative distribution
    and :math:`\Phi^{-1}` the standard-normal quantile function.

    Examples
    --------
    >>> import numpy as np
    >>> import elliptical_distribution_toolkit as ell_tk
    >>> x = np.array([-2.0, 0.0, 2.0])
    >>> print(np.round(ell_tk.studentt_to_gaussian_conversion(x, 5.0, 1.0), 4))
    [-1.6355  0.      1.6355]
    """
    stt_data = _validate.data_panel(stt_data, name="stt_data")
    nu = _validate.positive(nu, "nu", allow_inf=True)
    disp = _validate.positive(disp, "disp")

    uniform_data = scipy.stats.t.cdf(stt_data, df=nu, scale=disp)
    gaussian_data = scipy.stats.norm.ppf(uniform_data, loc=0, scale=1)

    return gaussian_data
