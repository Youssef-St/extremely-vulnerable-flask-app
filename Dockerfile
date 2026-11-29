FROM python:3.13-slim-trixie AS builder

RUN apt-get update \
    && apt-get -y upgrade \
    && apt-get -y install build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


FROM python:3.13-slim-trixie

RUN apt-get update \
    && apt-get -y upgrade \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --root-user-action=ignore --upgrade pip

COPY --from=builder /install /usr/local
COPY --chown=www-data:www-data . /srv/flask_app

WORKDIR /srv/flask_app

USER www-data
EXPOSE 8080
CMD ["uwsgi", "--ini", "uwsgi.ini"]