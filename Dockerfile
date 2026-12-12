# syntax=docker/dockerfile:1

# ---------------------------------------------------------------------------
# 1. CSS: Carbon (sass) + Tailwind -> theme/static/css/dist/styles.css
#    Used only by the prod target (dev builds CSS in the `css` compose service).
# ---------------------------------------------------------------------------
FROM node:22-slim AS css
WORKDIR /app/theme/static_src
COPY theme/static_src/package.json theme/static_src/package-lock.json ./
RUN npm ci --no-audit --no-fund
WORKDIR /app
# Tailwind scans templates / python / js for class names (@source in styles.css)
COPY theme ./theme
COPY templates ./templates
COPY apps ./apps
WORKDIR /app/theme/static_src
RUN npm run build


# ---------------------------------------------------------------------------
# 2. Python base
# ---------------------------------------------------------------------------
FROM python:3.13-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

COPY docker/entrypoint.sh /usr/local/bin/docker-entrypoint.sh
# strip CRLF in case the repo was checked out on Windows with autocrlf
RUN sed -i 's/\r$//' /usr/local/bin/docker-entrypoint.sh \
    && chmod +x /usr/local/bin/docker-entrypoint.sh

ENTRYPOINT ["docker-entrypoint.sh"]
EXPOSE 8000


# ---------------------------------------------------------------------------
# 3. dev: all dependencies (pytest, ruff, ty), source is bind-mounted
# ---------------------------------------------------------------------------
FROM base AS dev
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-install-project
COPY . .
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]


# ---------------------------------------------------------------------------
# 4. prod: runtime dependencies only, built CSS, collected static, gunicorn
# ---------------------------------------------------------------------------
FROM base AS prod
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
COPY --from=css /app/theme/static/css/dist ./theme/static/css/dist
RUN DJANGO_DEBUG=False DJANGO_SECRET_KEY=collectstatic-only \
    python manage.py collectstatic --noinput \
    && useradd --system --uid 1000 --home /app app \
    && chown -R app:app /app
USER app
CMD ["sh", "-c", "exec gunicorn autoservisu_sistema.wsgi:application --bind 0.0.0.0:8000 --workers ${GUNICORN_WORKERS:-3} --access-logfile -"]
