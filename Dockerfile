FROM python:3.13-alpine AS builder

RUN apk upgrade --no-cache \
    && apk add --no-cache build-base linux-headers

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


FROM python:3.13-alpine

RUN apk upgrade --no-cache \
    && pip uninstall -y pip \
    && addgroup -S app \
    && adduser -S -G app app

COPY --from=builder /install /usr/local
COPY --chown=app:app . /srv/flask_app

WORKDIR /srv/flask_app

USER app
EXPOSE 8080
CMD ["uwsgi", "--ini", "uwsgi.ini"]