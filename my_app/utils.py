import cv2
import imageio
import numpy as np
import tempfile
import os

def convert_to_gray(input_path):
    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS)

    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray_rgb = np.stack([gray, gray, gray], axis=-1)
        frames.append(gray_rgb)

    cap.release()

    temp_file = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False)
    temp_path = temp_file.name
    temp_file.close()

    imageio.mimwrite(temp_path, frames, fps=fps, codec='libx264')
    return temp_path