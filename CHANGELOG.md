# Changelog

## Unreleased

## 1.0.0 (2026-12-21)

### Changed

- `covariance_to_correlation`, `uv_studentt_centered_fit` and `mv_studentt_elliptical_fit` return frozen result types (`CorrelationDecomposition`, `CenteredStudentTFit`, `EllipticalStudentTFit`) whose fields are read by name. Tuple unpacking no longer works.
- `minimum_sample_count_for_statistical_variance_bounds` raises `ValueError` when no sample count meets the bounds, where it returned `nan`, and always returns an `int`.

### Added

- `CenteredStudentTFit.nu_capped`, `True` when the fitted degrees of freedom hit `nu_max`, and `EllipticalStudentTFit.df`, the degrees of freedom the fit used.
- Named array types (`DataPanel`, `Location`, `ScatterMatrix`, `CorrelationMatrix`, `WeightVector`, `DistanceVector`).
- Input validation: every public function raises a `ValueError` that names the argument and says what was expected.

### Upgrading from 0.3.0

```python
# 0.3.0
corr, std_devs = covariance_to_correlation(C)
nu, disp = uv_studentt_centered_fit(x)
loc_hat, scatter_hat, weights, n_iter = mv_studentt_elliptical_fit(data, df)

# 1.0.0
d = covariance_to_correlation(C)  # d.correlation_mtx, d.std_devs
uv = uv_studentt_centered_fit(x)  # uv.nu, uv.disp, uv.nu_capped
fit = mv_studentt_elliptical_fit(data, df)  # fit.loc_hat, fit.scatter_hat, ...
```

Computed values are unchanged.

## 0.3.0 (2026-12-20)

### Changed

- Licensed under MIT. Releases 0.0.1 and 0.2.0 remain under Apache-2.0.
- Requires Python 3.12 or later.

### Added

- Every public function has a complete docstring with shapes, formulas and a runnable example.
- Type annotations throughout, and a `py.typed` marker for type checkers.

The functions and their results are unchanged.

## 0.2.0 (2026-01-10)

### Added

- The toolkit functions and their tests.

## 0.0.1 (2025-08-02)

Skeletal release. The package's contents are based on Appendix C of _Signal Processing for Algorithmic Trading_ by Jay Damask.
