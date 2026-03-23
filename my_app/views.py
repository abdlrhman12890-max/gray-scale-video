import os
from django.shortcuts import render
from .forms import VideoForm
from .utils import convert_to_gray
from django.conf import settings

os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

def upload_video(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = request.FILES['video']

            input_path = os.path.join(settings.MEDIA_ROOT, video.name)
            
            # ✅ Fix: output filename matches what we return
            output_filename = 'gray_' + video.name
            output_path = os.path.join(settings.MEDIA_ROOT, output_filename)

            # Save uploaded video
            with open(input_path, 'wb+') as f:
                for chunk in video.chunks():
                    f.write(chunk)

            # Process video
            convert_to_gray(input_path, output_path)

            return render(request, 'result.html', {
                # ✅ Fix: leading slash so URL resolves correctly
                'video_url': '/media/' + output_filename
            })

    else:
        form = VideoForm()

    return render(request, 'upload.html', {'form': form})