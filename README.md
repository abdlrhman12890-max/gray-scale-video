# gray-scale-video

A Django web app that turns a video black and white. You upload a video in the browser, the server converts it frame by frame with OpenCV, and the result is shown on a page with a video player.

The conversion is real: every frame is read with OpenCV, converted to grayscale, stacked back into three equal channels (so the file stays a normal colour video that every player can open), and written out as MP4 with `imageio`.

## What each part does

| Path | What it is |
| --- | --- |
| `manage.py` | Django's command line entry point |
| `Gray_Scale/settings.py` | settings: apps, SQLite, `media/` folder, Whitenoise for static files, Cloudinary credentials, `ALLOWED_HOSTS = ['*']`, `SECRET_KEY` read from the `DJANGO_SECRET_KEY` environment variable |
| `Gray_Scale/urls.py` | root URL map, plus serving `media/` while `DEBUG` is on |
| `my_app/views.py` | `upload_video`: saves the uploaded file, converts it, uploads the result to Cloudinary, renders `result.html` |
| `my_app/utils.py` | `convert_to_gray`: the OpenCV loop and the MP4 writer |
| `my_app/forms.py` | one field, `video` |
| `template/upload.html` | the upload page (drag and drop zone, dark theme) |
| `template/result.html` | the result page with the video player |
| `requirements.txt` | Django, OpenCV headless, imageio, numpy, Pillow, Cloudinary, Whitenoise, gunicorn |
| `Procfile`, `runtime.txt` | deployment hints for a host such as Railway or Heroku |
| `run.bat` / `run.sh` | one-click start for Windows / macOS and Linux |

## What you need installed

- Python 3.10 or newer.
- Internet on the first run, to install the packages.
- No system ffmpeg: `imageio-ffmpeg` ships its own.

## Set the secret key first

`SECRET_KEY` is read from the environment and there is no fallback, so the app will not start until `DJANGO_SECRET_KEY` is set.

Linux or macOS:

```bash
export DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
```

Windows (cmd, keeps it for this user after a new terminal is opened):

```bat
setx DJANGO_SECRET_KEY "put-a-long-random-string-here"
```

On a host such as Railway or Heroku, add `DJANGO_SECRET_KEY` as an environment variable (config var) with a long random value.

`run.bat` and `run.sh` generate a random key for that run when `DJANGO_SECRET_KEY` is missing, so the one-click start works untouched; the generated key lives only in that session and is never written to a file in the repo. Set the variable yourself for a real deployment.

## Run it on Windows

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/) with **Add python.exe to PATH** ticked.
2. Double-click `run.bat`.

The first run creates `venv`, installs the requirements (about 100 MB, mostly OpenCV), prepares the database, starts the server and opens http://127.0.0.1:8000/.

## Run it on Linux or macOS

```bash
chmod +x run.sh
./run.sh
```

Same steps, and it never asks for `sudo`.

## Run it by hand

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver --insecure
```

`--insecure` matters: `DEBUG` is `False` in `settings.py`, and with `DEBUG = False` the development server refuses to serve static and media files unless `--insecure` is passed. The run files pass it for you.

## The one thing that needs your account

The view does not keep the converted video on the server: it uploads it to **Cloudinary** and shows the returned link. `Gray_Scale/settings.py` still holds the placeholder credentials (`your_cloud_name`, `your_api_key`, `your_api_secret`), so a real upload stops with `ValueError: Must supply api_key`. To make the last step work, put your own Cloudinary cloud name, API key and API secret in that dictionary.

Everything before that step works without any account: the page loads, the file uploads, and the grayscale conversion itself runs.

## Notes and limits

- `DEBUG = False` and `SECRET_KEY` taken from `DJANGO_SECRET_KEY`: no secret is stored in the repo. The app refuses to start if that variable is missing.
- Uploaded files are written to `media/` and deleted after conversion.
- `INSTALLED_APPS` used to list `django.contrib.staticfiles` twice, which makes Django refuse to start (`Application labels aren't unique, duplicates: staticfiles`). That duplicate is removed, and the project now starts.
