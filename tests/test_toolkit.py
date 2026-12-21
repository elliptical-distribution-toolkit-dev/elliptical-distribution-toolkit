"""Tests for the `elliptical-distribution-toolkit` package.

The tests that draw random numbers use the legacy global generator, seeded
with 0 before each test by the autouse fixture `legacy_seed`, so that every
regression value below is reproduced bit-for-bit.
"""

import dataclasses
import itertools

import numpy as np
import pytest
import scipy.optimize
import scipy.stats

import elliptical_distribution_toolkit as ell_tools

N_SAMPLES = 100_000
PRECISION = 4

LOC_1D = -3.1
DISP_1D = 7.0


# -----------------------------------------------------------------------------
# helpers and fixtures


def make_scatter_matrix(corr: np.ndarray, svs: np.ndarray) -> np.ndarray:
    """Build a scatter matrix from a correlation matrix and scales."""
    return np.diag(svs) @ corr @ np.diag(svs)


def assert_places(actual: float, desired: float, places: int) -> None:
    """Assert that `actual - desired` rounds to 0 at `places` decimals.

    The same test as `unittest.TestCase.assertAlmostEqual`.
    """
    assert round(actual - desired, places) == 0, (actual, desired, places)


def assert_rounded_equal(actual: np.ndarray, desired: np.ndarray) -> None:
    """Assert that two arrays agree once rounded to `PRECISION` decimals."""
    np.testing.assert_array_equal(
        np.round(actual, PRECISION), np.round(desired, PRECISION)
    )


@pytest.fixture(autouse=True)
def legacy_seed() -> None:
    """Seed the legacy global RNG before each test."""
    np.random.seed(0)


@pytest.fixture
def loc_2d() -> np.ndarray:
    return np.array([1, -2], dtype=float)


@pytest.fixture
def scatter_2d() -> np.ndarray:
    rho = -3.0 / 5
    corr = np.array([[1, rho], [rho, 1]], dtype=float)
    return make_scatter_matrix(corr, np.array([1, 2], dtype=float))


@pytest.fixture
def iso_contour_2d(
    loc_2d: np.ndarray, scatter_2d: np.ndarray
) -> tuple[np.ndarray, float]:
    """Points on the Ma2 = pi^2 iso-contour of (loc_2d, scatter_2d)."""
    l_scatter = np.linalg.cholesky(scatter_2d)
    thetas = np.linspace(-np.pi, np.pi, N_SAMPLES)
    radius = np.pi
    circular_pts = (
        radius * np.array([np.cos(thetas), np.sin(thetas)]).T + loc_2d
    )
    anisotropic_pts = (circular_pts - loc_2d) @ l_scatter.T + loc_2d
    return anisotropic_pts, radius


# -----------------------------------------------------------------------------
# t_distribution_samplecount_loss_factor

TABULATED_DF = [3, 4, 5, 6, 7, 8, 9, 10, 20, 50, 100]
TABULATED_LOSS = [66, 8.7, 3.5, 2.4, 2, 1.8, 1.6, 1.5, 1.2, 1.1, 1]


@pytest.mark.parametrize(
    ("df", "factor_theo"),
    list(zip(TABULATED_DF, TABULATED_LOSS, strict=True)),
    ids=[f"df={df}" for df in TABULATED_DF],
)
def test_loss_factor_at_tabulated_points(df: float, factor_theo: float):
    factor_test = ell_tools.t_distribution_samplecount_loss_factor(df)

    assert_places(factor_test, factor_theo, PRECISION)


@pytest.mark.parametrize(
    ("df_low", "df_high"),
    list(itertools.pairwise(TABULATED_DF)),
    ids=[f"df={lo}-{hi}" for lo, hi in itertools.pairwise(TABULATED_DF)],
)
def test_loss_factor_interpolation_is_below_the_chord(
    df_low: float, df_high: float
):
    loss_factor = ell_tools.t_distribution_samplecount_loss_factor
    loss_mean = np.mean([loss_factor(df_low), loss_factor(df_high)])
    loss_interp = loss_factor(np.mean([df_low, df_high]))

    # Jensen's inequality
    assert loss_mean >= loss_interp


# -----------------------------------------------------------------------------
# minimum_sample_count_for_statistical_variance_bounds

VAR_BOUND_PAIRS = list(itertools.product([1.05, 1.025], [0.9, 0.95, 0.975]))
N_SAMPLES_GAUSSIAN = [1431, 2339, 3309, 5487, 9003, 12760]
VAR_BOUND_IDS = [f"dev={dev}-qtl={qtl}" for dev, qtl in VAR_BOUND_PAIRS]


@pytest.mark.parametrize(
    ("var_bounds", "n_samples_theo"),
    list(zip(VAR_BOUND_PAIRS, N_SAMPLES_GAUSSIAN, strict=True)),
    ids=VAR_BOUND_IDS,
)
def test_minimum_sample_count_gaussian(
    var_bounds: tuple[float, float], n_samples_theo: int
):
    min_sample_count = (
        ell_tools.minimum_sample_count_for_statistical_variance_bounds
    )

    assert min_sample_count(*var_bounds) == n_samples_theo


@pytest.mark.parametrize(
    ("var_bounds", "n_samples_gaussian"),
    list(zip(VAR_BOUND_PAIRS, N_SAMPLES_GAUSSIAN, strict=True)),
    ids=VAR_BOUND_IDS,
)
def test_minimum_sample_count_studentt(
    var_bounds: tuple[float, float], n_samples_gaussian: int
):
    min_sample_count = (
        ell_tools.minimum_sample_count_for_statistical_variance_bounds
    )
    df = 4
    loss_factor = ell_tools.t_distribution_samplecount_loss_factor(df)
    n_samples_theo = np.round(loss_factor * n_samples_gaussian).astype(int)

    assert min_sample_count(*var_bounds, df) == n_samples_theo


@pytest.mark.parametrize("df", [None, 4], ids=["gaussian", "df=4"])
def test_minimum_sample_count_raises_when_the_solver_fails(
    monkeypatch: pytest.MonkeyPatch, df: float | None
):
    def failing_brentq(*args, **kwargs):
        raise RuntimeError("no convergence")

    monkeypatch.setattr(scipy.optimize, "brentq", failing_brentq)
    min_sample_count = (
        ell_tools.minimum_sample_count_for_statistical_variance_bounds
    )

    with pytest.raises(ValueError, match=r"no sample count in \[11, 100001\]"):
        min_sample_count(1.05, 0.9, df)


def test_minimum_sample_count_raises_when_no_count_meets_the_bounds():
    min_sample_count = (
        ell_tools.minimum_sample_count_for_statistical_variance_bounds
    )

    with pytest.raises(ValueError, match=r"no sample count in \[11, 100001\]"):
        min_sample_count(1.001, 0.9)


def test_minimum_sample_count_is_a_python_int():
    min_sample_count = (
        ell_tools.minimum_sample_count_for_statistical_variance_bounds
    )

    assert type(min_sample_count(1.05, 0.9)) is int
    assert type(min_sample_count(1.05, 0.9, df=5)) is int


# -----------------------------------------------------------------------------
# infer_data_dimension


def test_infer_data_dimension_of_a_1d_vector():
    assert ell_tools.infer_data_dimension(np.linspace(0, 1, 100)) == 1


@pytest.mark.parametrize("dim", [1, 2, 3, 4], ids=lambda d: f"dim={d}")
def test_infer_data_dimension_of_a_panel(dim: int):
    n_init = 1200
    data = np.arange(n_init).reshape(n_init // dim, dim)

    assert ell_tools.infer_data_dimension(data) == dim


# -----------------------------------------------------------------------------
# covariance_to_correlation


def test_covariance_to_correlation_round_trips():
    # all dimensions draw from one seeded stream, in this order
    for dim in range(2, 11):
        a = np.random.rand(dim, dim)
        cov_mtx_orig = 0.5 * (a + a.T) + dim * np.eye(dim)

        result = ell_tools.covariance_to_correlation(cov_mtx_orig)
        corr_mtx, std_devs = result.correlation_mtx, result.std_devs
        cov_mtx_test = np.diag(std_devs) @ corr_mtx @ np.diag(std_devs)

        assert np.round(np.trace(corr_mtx)).astype(int) == dim, dim
        assert np.all(np.linalg.eigvals(corr_mtx) > 0), dim
        assert_rounded_equal(cov_mtx_test, cov_mtx_orig)


# -----------------------------------------------------------------------------
# z_score


def test_z_score_of_random_samples():
    rvs = np.random.normal(LOC_1D, DISP_1D, N_SAMPLES)

    z_score_theo = (rvs - LOC_1D) / DISP_1D
    z_score_test = ell_tools.z_score(rvs, LOC_1D, DISP_1D)

    assert_rounded_equal(z_score_test, z_score_theo)


# -----------------------------------------------------------------------------
# point_weights_tdist_parametric


def test_point_weights_are_unity_for_gaussian_data(
    loc_2d: np.ndarray, scatter_2d: np.ndarray
):
    data = scipy.stats.multivariate_normal.rvs(loc_2d, scatter_2d, N_SAMPLES)

    weights_test = ell_tools.point_weights_tdist_parametric(
        data, np.inf, loc_2d, scatter_2d
    )

    assert weights_test.shape == (N_SAMPLES,)
    np.testing.assert_array_equal(weights_test, np.ones(N_SAMPLES))


def test_point_weights_for_1d_linear_samples():
    df = 4
    samples = np.linspace(-5, 5, N_SAMPLES)

    z_scores = ell_tools.z_score(samples, LOC_1D, DISP_1D)
    weights_theo = (df + 1) / (df + z_scores**2)
    weights_test = ell_tools.point_weights_tdist_parametric(
        samples, df, LOC_1D, DISP_1D**2
    )

    assert_rounded_equal(weights_test, weights_theo)


def test_point_weights_around_2d_iso_contour(
    loc_2d: np.ndarray,
    scatter_2d: np.ndarray,
    iso_contour_2d: tuple[np.ndarray, float],
):
    pts, radius = iso_contour_2d
    df = 13
    n_dim = 2

    weights_test = ell_tools.point_weights_tdist_parametric(
        pts, df, loc_2d, scatter_2d
    )
    weights_theo = (df + n_dim) / (df + radius**2) * np.ones(N_SAMPLES)

    assert_rounded_equal(weights_test, weights_theo)


# -----------------------------------------------------------------------------
# mahal_explicit


def test_mahal_explicit_along_1d_line():
    scatter = DISP_1D**2
    linear_pts = np.linspace(-5, 5, 100) + LOC_1D

    ma2_test = ell_tools.mahal_explicit(linear_pts, LOC_1D, scatter)
    ma2_theo = (linear_pts - LOC_1D) ** 2 / scatter

    assert_rounded_equal(ma2_test, ma2_theo)


def test_mahal_explicit_around_2d_iso_contour(
    loc_2d: np.ndarray,
    scatter_2d: np.ndarray,
    iso_contour_2d: tuple[np.ndarray, float],
):
    pts, radius = iso_contour_2d

    ma2_test = ell_tools.mahal_explicit(pts, loc_2d, scatter_2d)

    assert_rounded_equal(ma2_test, radius**2 * np.ones(N_SAMPLES))


# -----------------------------------------------------------------------------
# mahal_estimated

# The sample covariance of points spread evenly on a unit circle is I / 2, so
# estimated distances carry a factor of 2 that is divided out.
CIRCLE_CORRECTION = 0.5


def test_mahal_estimated_around_2d_iso_contour(
    iso_contour_2d: tuple[np.ndarray, float],
):
    pts, _ = iso_contour_2d
    weight_scale = 1.0 / 3.0
    weights = weight_scale * np.ones(N_SAMPLES)

    ma2_theo = (1 / weight_scale) * np.ones(N_SAMPLES)
    ma2_test = CIRCLE_CORRECTION * ell_tools.mahal_estimated(pts, weights)

    avg_err = np.linalg.norm(ma2_test - ma2_theo) / N_SAMPLES
    assert_places(avg_err, 0.0, PRECISION)


def test_mahal_estimated_scales_with_data_and_weights(
    loc_2d: np.ndarray, scatter_2d: np.ndarray
):
    l_scatter = np.linalg.cholesky(scatter_2d)
    scale = 1.0 / 3.0
    thetas = np.linspace(-np.pi, np.pi, N_SAMPLES)
    circular_pts = np.array([np.cos(thetas), np.sin(thetas)]).T + loc_2d
    pts = (circular_pts - loc_2d) @ l_scatter.T + loc_2d
    weights = np.ones(N_SAMPLES)

    def ma2(data: np.ndarray, w: np.ndarray) -> np.ndarray:
        return CIRCLE_CORRECTION * ell_tools.mahal_estimated(data, w)

    unscaled = ma2(pts, weights)
    data_scaled = ma2(scale * pts, weights)
    weight_scaled = ma2(pts, scale * weights)

    avg_err = np.linalg.norm(data_scaled - unscaled) / N_SAMPLES
    assert_places(avg_err, 0.0, PRECISION)
    avg_err = np.linalg.norm(weight_scaled - unscaled / scale) / N_SAMPLES
    assert_places(avg_err, 0.0, PRECISION)


# -----------------------------------------------------------------------------
# mv_studentt_elliptical_fit

DF_SWEEP = [3, 5, 7, 10, 20, 30, 40, 50]


def _fit_case_2d() -> dict:
    rho = -3.0 / 5
    corr = np.array([[1, rho], [rho, 1]], dtype=float)
    return {
        "loc": np.array([1, -2], dtype=float),
        "scatter": make_scatter_matrix(corr, np.array([1, 2], dtype=float)),
        "sample_scalings": [5, 2, 2, 2, 1, 1, 1, 1],
        "scatter_places": [2] * 8,
        "weight_places": [4] * 8,
    }


def _fit_case_3d() -> dict:
    rho_xy, rho_xz, rho_yz = 3.0 / 5, 2.0 / 5, 2.5 / 5
    corr = np.array(
        [[1, rho_xy, rho_xz], [rho_xy, 1, rho_yz], [rho_xz, rho_yz, 1]]
    )
    return {
        "loc": np.array([1, -2, 3]),
        "scatter": make_scatter_matrix(corr, np.sqrt([1, 2, 3])),
        "sample_scalings": [1] * 8,
        "scatter_places": [1] * 8,
        "weight_places": [3, 3, 4, 4, 4, 4, 4, 4],
    }


def _fit_case_4d() -> dict:
    rho_wx, rho_wy, rho_wz = 1.0 / 5, 0.5 / 5, 0.25 / 5
    rho_xy, rho_xz, rho_yz = 3.0 / 5, 2.0 / 5, 2.5 / 5
    corr = np.array(
        [
            [1, rho_wx, rho_wy, rho_wz],
            [rho_wx, 1, rho_xy, rho_xz],
            [rho_wy, rho_xy, 1, rho_yz],
            [rho_wz, rho_xz, rho_yz, 1],
        ]
    )
    # below df = 20 the scatter ratio is checked to lie in [0.7, 1.1]
    return {
        "loc": np.zeros(4),
        "scatter": make_scatter_matrix(corr, np.sqrt([1, 2, 3, 4])),
        "sample_scalings": [1] * 8,
        "scatter_places": [None, None, None, None, 1, 1, 1, 1],
        "weight_places": [3, 3, 3, 3, 4, 4, 4, 4],
    }


@pytest.mark.parametrize(
    "case",
    [_fit_case_2d(), _fit_case_3d(), _fit_case_4d()],
    ids=["dim=2", "dim=3", "dim=4"],
)
def test_mv_studentt_elliptical_fit_recovers_params(case: dict):
    n_samples = 10**6
    loc_vec, scatter_mtx = case["loc"], case["scatter"]

    # all df values draw from one seeded stream, in this order
    for i, df in enumerate(DF_SWEEP):
        mv_rvs = scipy.stats.multivariate_t.rvs(
            loc=loc_vec,
            shape=scatter_mtx,
            df=df,
            size=case["sample_scalings"][i] * n_samples,
        )
        weights_vec = ell_tools.point_weights_tdist_parametric(
            mv_rvs, df, loc_vec, scatter_mtx
        )

        fit = ell_tools.mv_studentt_elliptical_fit(mv_rvs, df, tol=1e-6)
        loc_hat, scatter_hat, weights_hat = (
            fit.loc_hat,
            fit.scatter_hat,
            fit.weights,
        )

        assert fit.df == df
        for loc_value, loc_est in zip(loc_vec, loc_hat, strict=True):
            assert_places(loc_value, loc_est, 2)

        ratios = scatter_hat.flatten() / scatter_mtx.flatten()
        scatter_places = case["scatter_places"][i]
        for ratio in ratios:
            if scatter_places is None:
                assert 0.7 <= ratio <= 1.1, (df, ratio)
            else:
                assert_places(ratio, 1.0, scatter_places)

        assert_places(
            np.linalg.norm(weights_vec - weights_hat) / n_samples,
            0.0,
            case["weight_places"][i],
        )


def test_mv_studentt_elliptical_fit_result_describes_the_fit():
    data = scipy.stats.multivariate_t.rvs(
        loc=[1.0, -1.0], shape=[[1.0, 0.3], [0.3, 2.0]], df=4.5, size=2000
    )

    fit = ell_tools.mv_studentt_elliptical_fit(data, 4.5)
    weights = ell_tools.point_weights_tdist_parametric(
        data, fit.df, fit.loc_hat, fit.scatter_hat
    )

    assert isinstance(fit, ell_tools.EllipticalStudentTFit)
    assert fit.df == 4.5
    assert isinstance(fit.n_iter, int)
    np.testing.assert_allclose(weights, fit.weights, atol=1e-3)


# -----------------------------------------------------------------------------
# uv_studentt_centered_fit


def test_uv_studentt_centered_fit_below_the_cap():
    data = 2.0 * scipy.stats.t.rvs(5, size=5000)

    fit = ell_tools.uv_studentt_centered_fit(data)

    assert isinstance(fit, ell_tools.CenteredStudentTFit)
    assert type(fit.nu) is float
    assert type(fit.disp) is float
    assert fit.nu_capped is False
    assert 3.0 < fit.nu < 8.0
    assert_places(fit.disp, 2.0, 0)


def test_uv_studentt_centered_fit_at_the_cap():
    data = np.random.standard_normal(5000)

    fit = ell_tools.uv_studentt_centered_fit(data, nu_max=50.0)

    assert fit.nu_capped is True
    assert fit.nu == 50.0


# -----------------------------------------------------------------------------
# result types


@pytest.mark.parametrize(
    ("result", "field"),
    [
        (
            ell_tools.CorrelationDecomposition(
                correlation_mtx=np.eye(2), std_devs=np.ones(2)
            ),
            "std_devs",
        ),
        (
            ell_tools.CenteredStudentTFit(nu=5.0, disp=1.0, nu_capped=False),
            "nu",
        ),
        (
            ell_tools.EllipticalStudentTFit(
                loc_hat=np.zeros(2),
                scatter_hat=np.eye(2),
                weights=np.ones(3),
                n_iter=1,
                df=4.0,
            ),
            "df",
        ),
    ],
    ids=["correlation", "uv-fit", "mv-fit"],
)
def test_results_are_frozen_and_not_tuples(result: object, field: str):
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(result, field, 0.0)
    with pytest.raises(TypeError):
        iter(result)


def test_results_are_keyword_only():
    with pytest.raises(TypeError):
        ell_tools.CenteredStudentTFit(5.0, 1.0, False)


def test_loss_factor_is_a_python_float():
    loss = ell_tools.t_distribution_samplecount_loss_factor(4.6)

    assert type(loss) is float


# -----------------------------------------------------------------------------
# input validation

_DATA_2D = np.array([[0.0, 0.0], [1.0, 0.5], [-1.0, 2.0]])
_DATA_1D = np.array([0.5, -1.0, 2.0])
_EYE2 = np.eye(2)
_T = ell_tools

_INVALID_CALLS = [
    # data panels
    ("not-real", _T.infer_data_dimension, (["a", "b"],), "real-valued"),
    ("3-D", _T.infer_data_dimension, (np.zeros((2, 2, 2)),), "1-D or 2-D"),
    ("1-record", _T.infer_data_dimension, (np.zeros((1, 2)),), "2 records"),
    ("0-cols", _T.infer_data_dimension, (np.zeros((3, 0)),), "1 column"),
    ("nan", _T.infer_data_dimension, (np.array([1.0, np.nan]),), "finite"),
    ("mahal-est-1d", _T.mahal_estimated, (_DATA_1D, np.ones(3)), "2-D"),
    ("uv-fit-2d", _T.uv_studentt_centered_fit, (_DATA_2D,), "1-D"),
    ("mv-fit-1d", _T.mv_studentt_elliptical_fit, (_DATA_1D, 4.0), "2-D"),
    (
        "st2g-data",
        _T.studentt_to_gaussian_conversion,
        (np.array([np.inf, 1.0]), 4.0, 1.0),
        "stt_data must be finite",
    ),
    # loc
    (
        "loc-length",
        _T.mahal_explicit,
        (_DATA_2D, np.zeros(3), _EYE2),
        "loc must be a scalar or have length N = 2",
    ),
    (
        "loc-nan",
        _T.mahal_explicit,
        (_DATA_2D, np.array([0.0, np.nan]), _EYE2),
        "loc must be finite",
    ),
    # scatter
    (
        "scatter-1d-shape",
        _T.mahal_explicit,
        (_DATA_1D, 0.0, _EYE2),
        "scalar for 1-D data",
    ),
    (
        "scatter-1d-sign",
        _T.mahal_explicit,
        (_DATA_1D, 0.0, -1.0),
        "scatter must be positive",
    ),
    (
        "scatter-shape",
        _T.point_weights_tdist_parametric,
        (_DATA_2D, 4.0, np.zeros(2), np.eye(3)),
        "N x N matrix with N = 2",
    ),
    (
        "scatter-nan",
        _T.mahal_explicit,
        (_DATA_2D, np.zeros(2), np.array([[1.0, np.nan], [np.nan, 1.0]])),
        "scatter must be finite",
    ),
    (
        "scatter-asym",
        _T.mahal_explicit,
        (_DATA_2D, np.zeros(2), np.array([[1.0, 0.5], [0.0, 1.0]])),
        "symmetric",
    ),
    (
        "scatter-not-pd",
        _T.mahal_explicit,
        (_DATA_2D, np.zeros(2), np.array([[1.0, 2.0], [2.0, 1.0]])),
        "positive-definite",
    ),
    # covariance
    (
        "cov-shape",
        _T.covariance_to_correlation,
        (np.zeros((2, 3)),),
        "square N x N",
    ),
    (
        "cov-nan",
        _T.covariance_to_correlation,
        (np.array([[1.0, np.nan], [np.nan, 1.0]]),),
        "covariance_mtx must be finite",
    ),
    (
        "cov-diag",
        _T.covariance_to_correlation,
        (np.array([[1.0, 0.0], [0.0, 0.0]]),),
        "positive diagonal",
    ),
    # weights
    (
        "weights-length",
        _T.mahal_estimated,
        (_DATA_2D, np.ones(2)),
        "length J = 3",
    ),
    (
        "weights-nan",
        _T.mahal_estimated,
        (_DATA_2D, np.array([1.0, np.nan, 1.0])),
        "weights must be finite",
    ),
    (
        "weights-sign",
        _T.mahal_estimated,
        (_DATA_2D, np.array([1.0, 0.0, 1.0])),
        "weights must be positive",
    ),
    # scalars
    (
        "df-bool",
        _T.t_distribution_samplecount_loss_factor,
        (True,),
        "real scalar",
    ),
    (
        "df-array",
        _T.t_distribution_samplecount_loss_factor,
        (np.ones(2),),
        "real scalar",
    ),
    (
        "df-text",
        _T.t_distribution_samplecount_loss_factor,
        ("four",),
        "real scalar",
    ),
    (
        "df-zero",
        _T.point_weights_tdist_parametric,
        (_DATA_2D, 0.0, np.zeros(2), _EYE2),
        r"df must be > 0 \(np.inf allowed\)",
    ),
    (
        "df-inf",
        _T.mv_studentt_elliptical_fit,
        (_DATA_2D, np.inf),
        "df must be finite and > 0",
    ),
    (
        "tol",
        _T.mv_studentt_elliptical_fit,
        (_DATA_2D, 4.0, 0.0),
        "tol must be finite and > 0",
    ),
    (
        "nu-max",
        _T.uv_studentt_centered_fit,
        (_DATA_1D, -1.0),
        "nu_max must be > 0",
    ),
    (
        "st2g-nu",
        _T.studentt_to_gaussian_conversion,
        (_DATA_1D, np.nan, 1.0),
        "nu must be > 0",
    ),
    (
        "st2g-disp",
        _T.studentt_to_gaussian_conversion,
        (_DATA_1D, 4.0, 0.0),
        "disp must be finite and > 0",
    ),
    (
        "deviation-bound",
        _T.minimum_sample_count_for_statistical_variance_bounds,
        (1.0, 0.9),
        "variance_deviation_bound must be finite and > 1",
    ),
    (
        "deviation-bound-inf",
        _T.minimum_sample_count_for_statistical_variance_bounds,
        (np.inf, 0.9),
        "variance_deviation_bound must be finite and > 1",
    ),
    (
        "quantile-bound",
        _T.minimum_sample_count_for_statistical_variance_bounds,
        (1.05, 1.0),
        "0.0 < variance_quantile_bound < 1.0",
    ),
    (
        "sample-count-df",
        _T.minimum_sample_count_for_statistical_variance_bounds,
        (1.05, 0.9, -2.0),
        "df must be > 0",
    ),
    # z_score
    (
        "z-loc",
        _T.z_score,
        (_DATA_1D, np.nan, 1.0),
        "loc must be finite",
    ),
    (
        "z-disp",
        _T.z_score,
        (_DATA_1D, 0.0, np.array([1.0, 0.0, 1.0])),
        "disp must be finite and > 0",
    ),
    (
        "z-loc-shape",
        _T.z_score,
        (_DATA_1D, np.zeros(2), 1.0),
        "loc of shape",
    ),
    (
        "z-disp-shape",
        _T.z_score,
        (_DATA_1D, 0.0, np.ones((3, 3))),
        "disp of shape",
    ),
]


@pytest.mark.parametrize(
    ("func", "args", "match"),
    [case[1:] for case in _INVALID_CALLS],
    ids=[case[0] for case in _INVALID_CALLS],
)
def test_invalid_inputs_raise_value_error(func, args: tuple, match: str):
    with pytest.raises(ValueError, match=match):
        func(*args)


def test_lists_are_accepted_as_arrays():
    ma2 = ell_tools.mahal_explicit(
        [[1.0, 0.0], [0.0, 1.0]], [0.0, 0.0], [[1.0, 0.0], [0.0, 1.0]]
    )

    np.testing.assert_array_equal(ma2, [1.0, 1.0])
