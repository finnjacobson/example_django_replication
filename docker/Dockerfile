FROM python:3.12-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEBIAN_FRONTEND=noninteractive

# системные либы для mysqlclient/lxml/Pillow/graphviz
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential pkg-config \
      default-libmysqlclient-dev \
      libjpeg62-turbo zlib1g libxml2 libxslt1.1 graphviz \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ставим только ПРОД-зависимости
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt


# код приложения (в деве перекроется volume’ом)
COPY . /app

# entrypoint
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8000

# ВАЖНО: здесь задаём дефолт — runserver.
# В деве ты переопределишь командой в compose (см. ниже).
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash","-lc","python manage.py runserver 0.0.0.0:8000"]
