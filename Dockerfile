# Reproduces the CI environment for elliptical-distribution-toolkit.
#
#   docker build -t elltk .
#   docker run --rm elltk pytest
#
# Keep the uv version and Python in step with UV_VERSION in .gitlab-ci.yml.
ARG UV_VERSION=0.11.32
ARG PYTHON_VERSION=3.12
FROM ghcr.io/astral-sh/uv:${UV_VERSION}-python${PYTHON_VERSION}-trixie-slim

ENV UV_PROJECT_ENVIRONMENT=/opt/venv-elltk \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH=/opt/venv-elltk/bin:$PATH

WORKDIR /app

# layer 1: dependencies only, rebuilt when uv.lock or pyproject.toml change
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project

# layer 2: the project itself
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

CMD ["pytest"]
