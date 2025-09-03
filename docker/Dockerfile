# syntax=docker/dockerfile:1.7
FROM python:3.12-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive

# Библиотеки для mysqlclient и части Python-зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential pkg-config \
      default-libmysqlclient-dev \
      libjpeg62-turbo zlib1g libxml2 libxslt1.1 graphviz \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Ставим зависимости один раз (кэшируется при билде)
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

# Точка входа
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8000
ENTRYPOINT ["/entrypoint.sh"]
# В dev будет runserver; CMD оставим по умолчанию
CMD ["bash","-lc","python manage.py runserver 0.0.0.0:8000"]
