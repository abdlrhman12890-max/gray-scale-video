import os
import tempfile

import cv2
import imageio.v2 as imageio

DEFAULT_FPS = 30.0
OUTPUT_CODEC = 'libx264'


def convert_to_gray(input_path):
    """Turn a video grayscale, writing frames out as they are decoded.

    The old version collected every frame in a list and handed the whole list
    to imageio at the end. A 720p frame is about 2.7 MB, so a few seconds of
    video needed hundreds of MB of RAM and the 512 MB instance died. Here each
    frame goes straight to the encoder, so memory stays flat however long or
    large the video is.
    """
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise ValueError('That file could not be read as a video.')

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps != fps or fps <= 0:  # 0, NaN or negative: fall back
        fps = DEFAULT_FPS

    temp_file = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False)
    temp_path = temp_file.name
    temp_file.close()

    writer = None
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray_rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
            if writer is None:
                writer = imageio.get_writer(
                    temp_path,
                    fps=fps,
                    codec=OUTPUT_CODEC,
                    # Pad odd sizes to an even number only; don't resize the video.
                    macro_block_size=2,
                    # veryfast keeps the encode short on a small instance, and
                    # two threads keeps x264 from grabbing a thread per host core.
                    output_params=['-preset', 'veryfast', '-threads', '2'],
                    ffmpeg_log_level='error',
                )
            writer.append_data(gray_rgb)
    finally:
        cap.release()
        if writer is not None:
            writer.close()

    if writer is None:
        try:
            os.remove(temp_path)
        except OSError:
            pass
        raise ValueError('No frames were found in that video.')

    return temp_path
