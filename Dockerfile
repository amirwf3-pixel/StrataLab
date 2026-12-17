# StrataLab web interface on a minimal Python image.
#
#   docker build -t stratalab .
#   docker run --rm -p 8000:8000 stratalab
#
# The image installs the package with its web extra and the WSGI server, and
# runs as an unprivileged user. It writes nothing to disk: no database, no
# upload directory, no cache. Uploaded form data lives in the request only.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    STRATALAB_BEHIND_PROXY=1

WORKDIR /app

# Dependencies first, so a source edit does not invalidate the install layer.
COPY pyproject.toml README.md LICENSE requirements-deploy.txt ./
COPY src ./src
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r requirements-deploy.txt

COPY gunicorn.conf.py wsgi.py ./

RUN useradd --create-home --uid 10001 stratalab
USER stratalab

EXPOSE 8000

# One worker pool, configured by gunicorn.conf.py from the environment.
CMD ["gunicorn", "-c", "gunicorn.conf.py", "--pythonpath", "/app", "wsgi:application"]
