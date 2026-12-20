<img src="https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/raw/main/images/elliptical-tile-logo.1500px.png" alt="elliptical-logo" height="150"> 


# Elliptical-Distribution Toolkit

[![pipeline status](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/badges/main/pipeline.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/pipelines)
[![coverage report](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/badges/main/coverage.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/commits/main)
[![license](https://img.shields.io/badge/License-MIT-blue.svg)](https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/blob/main/LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![python versions](https://img.shields.io/badge/py-%3E%3D3.12-blue)](https://pypi.python.org/pypi/elliptical-distribution-toolkit)
[![pypi version](https://img.shields.io/pypi/v/elliptical-distribution-toolkit.svg)](https://pypi.python.org/pypi/elliptical-distribution-toolkit)


## Overview

This package, `elliptical-distribution-toolkit`, provides a variety of functions that deal with multivariate elliptical distributions. Two key distributions are the multivariate (mv) Gaussian and mv Student-t. 

Among the provided functions, `mahal_explicit` and `mahal_estimate` resolve longstanding issues with other implementations of the Mahalanobis distance calculation wherein the latter do not properly handle vectorized input whereas the implementations in this package do. 


## Package Installation

`elliptical-distribution-toolkit` is published on [PyPI](https://pypi.org/project/elliptical-distribution-toolkit/). Install it with `pip`,

```bash
$ pip install elliptical-distribution-toolkit
```

or add it to a uv project:

```bash
$ uv add elliptical-distribution-toolkit
```

Once installed, the package is importable to Python:

```python
>>> import elliptical_distribution_toolkit as ell_tk
```

## Package Dependency

`elliptical-distribution-toolkit` requires [Python >= 3.12](https://www.python.org/) and depends on [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/).


## Buell Lane Press

[Buell Lane Press](https://buell-lane-press.co) is the package sponsor. 

