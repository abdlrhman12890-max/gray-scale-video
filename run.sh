#!/usr/bin/env bash
# Gray Scale Video - one-file start for macOS and Linux.
# Creates a private virtual environment on the first run, installs the
# requirements, prepares the database, starts the server and opens the browser.
set -u
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "Python 3 is not installed. Install python3 (and python3-venv) and run this again."
    exit 1
fi

if [ ! -x venv/bin/python ]; then
    echo "First run: creating a private Python environment in this folder..."
    "$PY" -m venv venv || { echo "Could not create venv. On Debian/Ubuntu install python3-venv."; exit 1; }
fi

if ! venv/bin/python -c "import django, cv2, imageio, cloudinary" >/dev/null 2>&1; then
    echo "Installing the requirements. This is about 100 MB and needs internet..."
    venv/bin/python -m pip install --disable-pip-version-check --quiet -r requirements.txt || {
        echo "Could not install the requirements. Check the internet connection and run this again."; exit 1; }
fi

if [ -z "${DJANGO_SECRET_KEY:-}" ]; then
    DJANGO_SECRET_KEY="$("$PY" -c 'import secrets; print(secrets.token_urlsafe(50))')"
    export DJANGO_SECRET_KEY
    echo "No DJANGO_SECRET_KEY set: generated one for this run only (nothing saved to disk)."
fi

echo "Preparing the database..."
venv/bin/python manage.py migrate --noinput || exit 1

URL="http://127.0.0.1:8000/"
echo "Starting the server on $URL"
( sleep 3; (xdg-open "$URL" >/dev/null 2>&1 || open "$URL" >/dev/null 2>&1) ) &
echo "Keep this window open while you use the app. Closing it stops it."
exec venv/bin/python manage.py runserver 127.0.0.1:8000 --insecure
