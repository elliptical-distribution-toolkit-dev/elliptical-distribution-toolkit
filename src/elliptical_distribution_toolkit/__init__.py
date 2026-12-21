"""Tools for multivariate elliptical distributions.

The package covers the multivariate Gaussian and Student-t distributions:
Mahalanobis distances with given or estimated parameters, robust Student-t
location and scatter estimation, point weights, univariate Student-t fits
and conversion to Gaussian, and sample-count bounds on the sample variance.
All public functions are re-exported here from `toolkit`, and the result
and named array types from `types`.
"""

from importlib.metadata import version as _version

# single version source: pyproject.toml, read from installed package metadata
__version__ = _version("elliptical-distribution-toolkit")

# Import the toolkit functions
from .toolkit import (
    covariance_to_correlation,
    infer_data_dimension,
    mahal_estimated,
    mahal_explicit,
    minimum_sample_count_for_statistical_variance_bounds,
    mv_studentt_elliptical_fit,
    point_weights_tdist_parametric,
    studentt_to_gaussian_conversion,
    t_distribution_samplecount_loss_factor,
    uv_studentt_centered_fit,
    z_score,
)

# Import the result and named array types
from .types import (
    CenteredStudentTFit,
    CorrelationDecomposition,
    CorrelationMatrix,
    DataPanel,
    DistanceVector,
    EllipticalStudentTFit,
    Location,
    ScatterMatrix,
    WeightVector,
)
