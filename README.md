<img src="https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/raw/main/images/elliptical-tile-logo.1500px.png" alt="elliptical-logo" height="150"> 


# Elliptical-Distribution Toolkit

## Overview

This package, `elliptical-distribution-toolkit`, provides a variety of functions that deal with multivariate elliptical distributions. Two key distributions are the multivariate (mv) Gaussian and mv Student-t. 

Among the provided functions, `mahal_explicit` and `mahal_estimate` resolve longstanding issues with other implementations of the Mahalanobis distance calculation wherein the latter do not properly handle vectorized input whereas the implementations in this package do. 


## Package Installation

The two package hosts for `elliptical-distribution-toolkit` are [PyPi]() and [Conda-Forge](). The packages are identical and the only difference is the means of delivery. From PyPi, use `pip`,

```bash
$ pip install elliptical-distribution-toolkit
```

and from Conda-Forge use `conda`:

```bash
$ conda install -c conda-forge elliptical-distribution-toolkit
```

Once installed, the package is importable to Python:

```python
>>> import elliptical_distribution_toolkit as ell_tk
```

## Package Dependency

The only dependencies `elliptical-distribution-toolkit` has at this time is on [python >= 3.7](https://www.python.org/) and [numpy >= 1.23](https://www.numpy.org/). 


## Buell Lane Press

[Buell Lane Press](https://buell-lane-press.co) is the package sponsor. 

