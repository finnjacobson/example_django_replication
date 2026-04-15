# Production Dockerfile for Django app (Gunicorn)
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive

# System deps required by mysqlclient, Pillow, lxml, graphviz (used by pydot),
# and a MySQL client CLI for the entrypoint wait-for-db check.
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        pkg-config \
        default-libmysqlclient-dev \
        default-mysql-client \
        libjpeg62-turbo \
        zlib1g \
        libxml2 \
        libxslt1.1 \
        graphviz \
        curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better layer caching)
COPY requirements.txt /app/requirements.txt
RUN python -m pip install --upgrade pip setuptools wheel \
 && python -m pip install --no-cache-dir -r /app/requirements.txt

# Copy project
COPY . /app

# Collectstatic at build time so the image is self-contained even before the
# entrypoint runs. The entrypoint will re-run it against the shared volume at
# startup so nginx can serve the files.
ENV DJANGO_SETTINGS_MODULE=core.settings
RUN python manage.py collectstatic --noinput || true

# Entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "core.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
