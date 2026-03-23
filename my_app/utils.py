import cv2
import imageio
import numpy as np

def convert_to_gray(input_path, output_path):
    cap = cv2.VideoCapture(input_path)

    fps = cap.get(cv2.CAP_PROP_FPS)

    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # imageio محتاج 3 channels فنكرر الـ gray 3 مرات
        gray_rgb = np.stack([gray, gray, gray], axis=-1)
        frames.append(gray_rgb)

    cap.release()

    # كتابة الفيديو بـ H.264 مباشرة بدون ffmpeg خارجي
    imageio.mimwrite(output_path, frames, fps=fps, codec='libx264')