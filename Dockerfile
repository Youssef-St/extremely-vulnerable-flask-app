FROM python:3.13-slim-trixie

RUN apt-get update \
    && apt-get -y upgrade \
    && apt-get -y install nginx python3-dev build-essential uwsgi uwsgi-plugin-python3 \
    && rm -rf /var/lib/apt/lists/*

COPY conf/nginx.conf /etc/nginx
COPY --chown=www-data:www-data . /srv/flask_app

WORKDIR /srv/flask_app
RUN pip install --no-cache-dir -r requirements.txt --src /usr/local/src
CMD service nginx start; uwsgi --ini uwsgi.ini