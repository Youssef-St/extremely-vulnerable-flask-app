FROM python:3.13-slim-trixie

RUN apt-get update \
    && apt-get -y upgrade \
    && apt-get -y install python3-dev build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY --chown=www-data:www-data . /srv/flask_app

WORKDIR /srv/flask_app
RUN pip install --no-cache-dir -r requirements.txt --src /usr/local/src

USER www-data
EXPOSE 8080
CMD ["uwsgi", "--ini", "uwsgi.ini"]