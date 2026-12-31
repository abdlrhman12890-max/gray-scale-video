import os
import secrets
import shutil
import time
import uuid

from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.shortcuts import render
from django.urls import reverse

from .forms import VideoForm
from .utils import (
    MAX_CONVERT_SECONDS,
    conversion_estimate,
    convert_to_gray,
    longest_supported_seconds,
)

# A converted video that nobody downloads is removed after this long.
RESULT_TTL_SECONDS = 60 * 60
DOWNLOAD_CHUNK = 64 * 1024


def human_duration(seconds):
    seconds = int(round(seconds))
    if seconds < 90:
        return f'{seconds} seconds'
    minutes, rest = divmod(seconds, 60)
    if rest < 10:
        return '1 minute' if minutes == 1 else f'{minutes} minutes'
    unit = 'minute' if minutes == 1 else 'minutes'
    return f'{minutes} {unit} {rest} seconds'


def too_long_message(estimate):
    """Say what the limit is in the uploader's own terms."""
    at_this_size = longest_supported_seconds(
        estimate['width'], estimate['height'], estimate['fps']
    )
    return (
        f"That video is {human_duration(estimate['seconds'])} long at "
        f"{estimate['width']}\u00d7{estimate['height']}, which would take about "
        f"{human_duration(estimate['convert_seconds'])} to convert. The free "
        f"server can only convert for about {human_duration(MAX_CONVERT_SECONDS)} "
        f"at a time, which is roughly {human_duration(at_this_size)} of video at "
        f"this size. Trim it to that length, or export it at a lower resolution, "
        f"then upload it again."
    )


def results_dir():
    path = os.path.join(settings.MEDIA_ROOT, 'results')
    os.makedirs(path, exist_ok=True)
    return path


def remove_old_results():
    """Delete converted files older than an hour. Runs on every new conversion."""
    cutoff = time.time() - RESULT_TTL_SECONDS
    folder = results_dir()
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        try:
            if os.path.isfile(path) and os.path.getmtime(path) < cutoff:
                os.remove(path)
        except OSError:
            pass


def stream_and_delete(path):
    """Send the file in chunks, then delete it once the response is finished."""
    try:
        with open(path, 'rb') as stored:
            while True:
                chunk = stored.read(DOWNLOAD_CHUNK)
                if not chunk:
                    break
                yield chunk
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def upload_video(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = request.FILES['video']

            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            suffix = os.path.splitext(video.name)[1].lower()
            suffix = ''.join(c for c in suffix if c.isalnum() or c == '.')[:10]
            input_path = os.path.join(
                settings.MEDIA_ROOT, 'upload-' + uuid.uuid4().hex + suffix
            )

            with open(input_path, 'wb+') as target:
                for chunk in video.chunks():
                    target.write(chunk)

            try:
                # Check the length before converting: an over-long clip would
                # only die on the server's request timeout minutes later.
                estimate = conversion_estimate(input_path)
                if estimate and estimate['convert_seconds'] > MAX_CONVERT_SECONDS:
                    return render(request, 'upload.html', {
                        'form': form,
                        'error': too_long_message(estimate),
                    })

                converted_path = convert_to_gray(input_path)
            finally:
                try:
                    os.remove(input_path)
                except OSError:
                    pass

            remove_old_results()

            # Random, unguessable name: the download link is the only way in.
            token = secrets.token_urlsafe(24)
            stored_path = os.path.join(results_dir(), token + '.mp4')
            shutil.move(converted_path, stored_path)

            return render(request, 'result.html', {
                'download_url': reverse('download', args=[token]),
            })
    else:
        form = VideoForm()

    return render(request, 'upload.html', {'form': form})


def download_result(request, token):
    """Send the converted file once, then remove it from the server."""
    name = os.path.basename(token)
    path = os.path.join(results_dir(), name + '.mp4') if name else ''

    if not path or not os.path.isfile(path):
        return HttpResponse(
            '<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<title>File not available</title></head>'
            '<body style="font-family:sans-serif;background:#0f0f0f;color:#dddddd;'
            'text-align:center;padding:80px">'
            '<h2>This file is no longer available</h2>'
            '<p>It was already downloaded, or it expired an hour after it was converted.</p>'
            '<p><a style="color:#99ccff" href="/">Convert another video</a></p>'
            '</body></html>',
            status=410,
        )

    response = FileResponse(
        stream_and_delete(path),
        as_attachment=True,
        filename='grayscale-' + name[:8] + '.mp4',
        content_type='video/mp4',
    )
    # FileResponse only fills in the download headers when it gets a real file
    # object, and here it gets the generator that deletes the file afterwards.
    response['Content-Disposition'] = (
        'attachment; filename="grayscale-' + name[:8] + '.mp4"'
    )
    return response
