<img src="https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/raw/main/images/elliptical-tile-logo.1500px.png" alt="elliptical-logo" height="150">


# Elliptical-Distribution Toolkit

[![pipeline status](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/badges/main/pipeline.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/pipelines)
[![coverage report](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/badges/main/coverage.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/commits/main)
[![license](https://img.shields.io/badge/License-MIT-blue.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/blob/main/LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![python versions](https://img.shields.io/badge/py-%3E%3D3.12-blue)](https://pypi.python.org/pypi/elliptical-distribution-toolkit)
[![pypi version](https://img.shields.io/pypi/v/elliptical-distribution-toolkit.svg)](https://pypi.python.org/pypi/elliptical-distribution-toolkit)


## What it is

`elliptical-distribution-toolkit` provides tools for multivariate elliptical
distributions, chiefly the Gaussian and the Student-t:

- vectorized squared Mahalanobis distances, with the location and scatter given
  (`mahal_explicit`) or estimated from the data (`mahal_estimated`);
- Student-t point weights for each record of a data panel;
- a robust multivariate Student-t location and scatter fit, and a centered
  univariate Student-t fit;
- the conversion of Student-t data to Gaussian data, and sample-count bounds on
  the sample variance.


## Installation

`elliptical-distribution-toolkit` is published on
[PyPI](https://pypi.org/project/elliptical-distribution-toolkit/). Install it
with `pip`,

```bash
$ pip install elliptical-distribution-toolkit

```

or add it to a uv project:

```bash
$ uv add elliptical-distribution-toolkit

```


## Quick start

A robust fit of heavy-tailed daily asset returns. The returns are drawn from a
Student-t distribution with a known scatter, and the fit recovers it.

```python
>>> # imports, and four decimals when printing arrays
>>> import numpy as np
>>> import elliptical_distribution_toolkit as ell_tk
>>> np.set_printoptions(precision=4, suppress=True)

>>> # scatter matrix of the daily returns of three assets, in percent units
>>> C = np.array(
...     [[1.44, 0.54, 0.36], [0.54, 0.81, 0.27], [0.36, 0.27, 0.64]]
... )
>>> C
array([[1.44, 0.54, 0.36],
       [0.54, 0.81, 0.27],
       [0.36, 0.27, 0.64]])

>>> # its correlation matrix and dispersions
>>> d = ell_tk.covariance_to_correlation(C)
>>> d.correlation_mtx
array([[1.   , 0.5  , 0.375],
       [0.5  , 1.   , 0.375],
       [0.375, 0.375, 1.   ]])
>>> d.std_devs
array([1.2, 0.9, 0.8])

>>> # 5000 days of returns drawn from St(4, loc, C), seeded
>>> loc = np.array([0.05, 0.03, 0.02])
>>> rng = np.random.default_rng(3)
>>> z = rng.standard_normal((5000, 3)) @ np.linalg.cholesky(C).T
>>> chi = np.sqrt(rng.chisquare(4, size=(5000, 1)) / 4)
>>> data = loc + z / chi

>>> # robust Student-t fit of location and scatter, given df = 4
>>> fit = ell_tk.mv_studentt_elliptical_fit(data, df=4.0)
>>> fit.loc_hat
array([0.0352, 0.0167, 0.0375])
>>> fit.scatter_hat
array([[1.4297, 0.543 , 0.3679],
       [0.543 , 0.8105, 0.2726],
       [0.3679, 0.2726, 0.6282]])
>>> fit.n_iter
21

>>> # squared distances under the fit; Ma2 / 3 is F(3, 4) distributed, so
>>> # about 1% of the days fall outside the 99% ellipse
>>> import scipy.stats
>>> ma2 = ell_tk.mahal_explicit(data, fit.loc_hat, fit.scatter_hat)
>>> threshold = 3 * scipy.stats.f.ppf(0.99, 3, 4)
>>> print(f"{np.mean(ma2 > threshold):.4f}")
0.0080

>>> # the check: the fit recovers the scatter the returns were drawn from
>>> bool(np.allclose(fit.scatter_hat, C, rtol=0.1))
True

```


## Inputs

| Argument | Shape | Meaning |
|---|---|---|
| `data` | (J, N), or (J,) where documented | Data panel: J records in rows, N dimensions in columns; finite, with J >= 2 |
| `loc` | scalar or (N,) | Location |
| `scatter` | (N, N), or a scalar for 1-D data | Symmetric positive-definite scatter matrix |
| `df` | scalar | Student-t degrees of freedom, > 0; `np.inf` (the Gaussian case) where documented |
| `weights` | (J,) | Positive weight of each record |

Every public function validates its inputs. A wrong shape, a non-finite value,
an asymmetric or indefinite scatter, or an out-of-range scalar raises a
`ValueError` that names the argument and says what was expected.


## Results

| Function | Result | Fields |
|---|---|---|
| `covariance_to_correlation` | `CorrelationDecomposition` | `correlation_mtx` (N, N), `std_devs` (N,) |
| `uv_studentt_centered_fit` | `CenteredStudentTFit` | `nu`, `disp`, `nu_capped` |
| `mv_studentt_elliptical_fit` | `EllipticalStudentTFit` | `loc_hat` (N,), `scatter_hat` (N, N), `weights` (J,), `n_iter`, `df` |

The result types are frozen dataclasses whose fields are read by name. The
distance and weight functions return arrays of shape (J,);
`studentt_to_gaussian_conversion` and `z_score` return arrays of the shape of
their data.


## Functions

| Area | Function | What it does |
|---|---|---|
| Distances | `mahal_explicit` | Squared Mahalanobis distances for a given location and scatter |
| Distances | `mahal_estimated` | Squared Mahalanobis distances with location and scatter estimated from weighted data |
| Distances | `z_score` | Signed distance from a location in units of a dispersion |
| Weights | `point_weights_tdist_parametric` | Student-t weight of each record, for a given location and scatter |
| Fitting | `mv_studentt_elliptical_fit` | Robust multivariate Student-t location and scatter, given df |
| Fitting | `uv_studentt_centered_fit` | Centered univariate Student-t degrees of freedom and dispersion |
| Conversion | `covariance_to_correlation` | Correlation matrix and dispersions from a covariance matrix |
| Conversion | `studentt_to_gaussian_conversion` | Maps Student-t data to standard-normal data, preserving ranks |
| Sample size | `minimum_sample_count_for_statistical_variance_bounds` | Smallest sample count that bounds the sample variance |
| Sample size | `t_distribution_samplecount_loss_factor` | Student-t multiple of the Gaussian sample count |
| Utility | `infer_data_dimension` | Dimension N of a data panel |


## Dependencies

`elliptical-distribution-toolkit` requires [Python >= 3.12](https://www.python.org/)
and depends on [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/).


## About

The package's contents are based on Appendix C of _Signal Processing for
Algorithmic Trading_ by Jay Damask. It is licensed under the
[MIT license](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/blob/main/LICENSE).


## Sponsor

[Buell Lane Press](https://buell-lane-press.co) is the package sponsor.
