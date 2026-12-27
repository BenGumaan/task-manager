# ---- Stage 1: install the Python packages ----
FROM python:3.14-slim AS build

# uv is one program file, so we can copy it from its official image.
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv

# Compile Python files now, so the app starts faster.
ENV UV_COMPILE_BYTECODE=1
# Copy packages out of the cache: links do not work between the cache and the image.
ENV UV_LINK_MODE=copy
# Use the Python of this image. Do not download another one.
ENV UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Only these two files decide which packages we need. While they stay the same, Docker
# reuses the result of the next step, also when the app code changes.
COPY pyproject.toml uv.lock ./

# --locked: stop when uv.lock is out of date. --no-dev: no pytest, mypy or Ruff.
# The cache mount keeps downloads for the next build. It is not part of the image.
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev


# ---- Stage 2: the image that runs ----
FROM python:3.14-slim

# Show logs immediately, and use the packages from the virtual environment.
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"

# The running app never installs packages, so it does not need pip. Less software in the
# image means fewer security problems.
RUN pip uninstall --yes --root-user-action=ignore pip

# A normal user without root rights. Kubernetes can check a number, but not a name.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

# The files belong to root, so the app can read its own code but not change it.
COPY --from=build /app/.venv .venv
COPY alembic.ini start-with-migrations.sh ./
COPY alembic alembic
COPY app app

USER 10001

# Documentation only: this line does not open the port.
EXPOSE 8000

# 0.0.0.0: accept connections from outside the container, not only from inside.
# The [...] form starts uvicorn directly, so it receives the stop signal from Docker.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
