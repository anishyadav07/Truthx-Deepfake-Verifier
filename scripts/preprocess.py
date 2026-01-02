"""
Preprocessing script:
- Extract frames from video files (every N frames)
- Extract audio using ffmpeg and save as WAV
- Generate spectrogram PNGs from extracted WAV files

Usage:
  python scripts/preprocess.py --input data/demo --output outputs --frame-skip 30

Requirements:
- ffmpeg must be installed and available on PATH for audio extraction
- Install Python deps: `pip install -r requirements.txt`
"""
import os
import argparse
import subprocess
import shutil
import cv2
import math
from scipy.io import wavfile
import matplotlib.pyplot as plt
import numpy as np


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)


def extract_frames(video_path, out_dir, skip=30):
    ensure_dir(out_dir)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Failed to open video: {video_path}")
        return 0

    frame_count = 0
    saved = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_count % skip == 0:
            fname = os.path.join(out_dir, f"frame_{saved:06d}.jpg")
            cv2.imwrite(fname, frame)
            saved += 1
        frame_count += 1
    cap.release()
    print(f"Extracted {saved} frames from {video_path}")
    return saved


def extract_audio_ffmpeg(video_path, out_wav_path):
    # Use ffmpeg to extract audio to WAV PCM 16
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "1", out_wav_path
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"Extracted audio to {out_wav_path}")
        return True
    except Exception as e:
        print(f"ffmpeg audio extraction failed for {video_path}: {e}")
        return False


def make_spectrogram(wav_path, out_png_path):
    try:
        sr, data = wavfile.read(wav_path)
        if data.ndim > 1:
            data = data.mean(axis=1)
        fig = plt.figure(figsize=(6,4))
        plt.specgram(data, Fs=sr, NFFT=1024, noverlap=512, cmap='magma')
        plt.axis('off')
        plt.savefig(out_png_path, bbox_inches='tight', pad_inches=0)
        plt.close(fig)
        print(f"Saved spectrogram {out_png_path}")
        return True
    except Exception as e:
        print(f"Failed to create spectrogram for {wav_path}: {e}")
        return False


def is_video_file(fname):
    ext = os.path.splitext(fname)[1].lower()
    return ext in ('.mp4', '.mov', '.avi', '.mkv')


def process_dir(input_dir, output_dir, frame_skip=30, no_audio=False):
    ensure_dir(output_dir)
    ffmpeg_available = shutil.which('ffmpeg') is not None
    if no_audio:
        print('Audio extraction disabled by --no-audio flag; skipping audio/spectrogram steps.')
    elif not ffmpeg_available:
        print('ffmpeg not found on PATH — audio extraction and spectrogram generation will be skipped.')
    for root, _, files in os.walk(input_dir):
        for f in files:
            path = os.path.join(root, f)
            rel = os.path.relpath(path, input_dir)
            name = os.path.splitext(rel.replace(os.sep, '_'))[0]

            if is_video_file(f):
                print('\nProcessing video:', path)
                frames_out = os.path.join(output_dir, 'frames', name)
                audio_out_dir = os.path.join(output_dir, 'audio')
                ensure_dir(audio_out_dir)
                wav_path = os.path.join(audio_out_dir, f"{name}.wav")
                extract_frames(path, frames_out, skip=frame_skip)
                # audio / spectrogram
                if not no_audio and ffmpeg_available:
                    ok = extract_audio_ffmpeg(path, wav_path)
                    if ok:
                        spec_out = os.path.join(output_dir, 'specs')
                        ensure_dir(spec_out)
                        make_spectrogram(wav_path, os.path.join(spec_out, f"{name}.png"))
                else:
                    print('Skipping audio/spectrogram for', path)
            else:
                # treat as image (copy to frames folder)
                print('\nProcessing image:', path)
                frames_out = os.path.join(output_dir, 'frames', name)
                ensure_dir(frames_out)
                try:
                    img = cv2.imread(path)
                    if img is None:
                        print(f"Failed to read image {path}")
                        continue
                    outp = os.path.join(frames_out, 'img_000000.jpg')
                    cv2.imwrite(outp, img)
                except Exception as e:
                    print(f"Error copying image {path}: {e}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='data/demo', help='Input directory with media')
    parser.add_argument('--output', default='outputs', help='Output base directory')
    parser.add_argument('--frame-skip', type=int, default=30, help='Save one frame every N frames')
    parser.add_argument('--no-audio', action='store_true', help='Skip audio extraction and spectrogram generation')
    args = parser.parse_args()

    process_dir(args.input, args.output, frame_skip=args.frame_skip, no_audio=args.no_audio)

if __name__ == '__main__':
    main()
