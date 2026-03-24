import os
import cloudinary.uploader
from django.shortcuts import render
from .forms import VideoForm
from .utils import convert_to_gray
from django.conf import settings

def upload_video(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = request.FILES['video']

            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            input_path = os.path.join(settings.MEDIA_ROOT, video.name)

            with open(input_path, 'wb+') as f:
                for chunk in video.chunks():
                    f.write(chunk)

            temp_output = convert_to_gray(input_path)

            result = cloudinary.uploader.upload(
                temp_output,
                resource_type='video',
                folder='grayscale_videos'
            )

            os.remove(input_path)
            os.remove(temp_output)

            return render(request, 'result.html', {
                'video_url': result['secure_url']
            })
    else:
        form = VideoForm()

    return render(request, 'upload.html', {'form': form})