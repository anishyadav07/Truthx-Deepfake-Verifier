from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import cv2
import logging
from PIL import Image
from PIL.ExifTags import TAGS
from ai.image_detector import analyze_image
from ai.models import DetectorModel
import shutil
import numpy as np


# ---------------- APP SETUP ----------------
app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "mp4", "avi", "mov"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- NLP MODEL (CAPTION ONLY) ----------------
# ---------------- HELPERS ----------------
# Lightweight caption heuristic (replaces heavy transformer model for demo)
def caption_ai_score(caption):
    if not caption or caption.strip() == "":
        return 0
    # simple heuristic: longer, verbose captions more likely to be AI-generated
    length = len(caption)
    if length > 120:
        return 70
    else:
        return 30
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def image_forensic_score(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    noise = cv2.Laplacian(gray, cv2.CV_64F).var()

    if noise > 120:
        return 20    # very likely real
    elif noise > 60:
        return 45    # mixed
    else:
        return 75    # suspicious (AI-like)


def metadata_score(image_path):
    try:
        img = Image.open(image_path)
        exif = img._getexif()
        if exif:
            return 15   # camera metadata present
        else:
            return 40
    except:
        return 40


    
# configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

# initialize detector model (falls back to heuristic if torch not present)
detector_model = DetectorModel()


def extract_first_frame(video_path, out_path):
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        return None
    cv2.imwrite(out_path, frame)
    return out_path


def save_thumbnail_and_edges(image_path, out_dir):
    """Save a thumbnail and an edge-map to out_dir and return relative paths."""
    os.makedirs(out_dir, exist_ok=True)
    img = cv2.imread(image_path)
    if img is None:
        return None, None
    # thumbnail
    thumb = cv2.resize(img, (240, 240), interpolation=cv2.INTER_AREA)
    thumb_path = os.path.join(out_dir, 'thumb.jpg')
    cv2.imwrite(thumb_path, thumb)
    # edge map
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    # convert edges to 3-channel for nicer display
    edges_color = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    edges_path = os.path.join(out_dir, 'edges.jpg')
    cv2.imwrite(edges_path, edges_color)
    # return web paths (static/evidence)
    rel = os.path.relpath(out_dir, start=os.path.join(os.getcwd(), 'static'))
    web_thumb = f"/static/{rel.replace(os.sep, '/')}/thumb.jpg"
    web_edges = f"/static/{rel.replace(os.sep, '/')}/edges.jpg"
    return web_thumb, web_edges



def video_forensic_score(video_path):
    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    smooth_frames = 0

    while cap.isOpened() and frame_count < 30:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        noise = cv2.Laplacian(gray, cv2.CV_64F).var()

        if noise < 50:
            smooth_frames += 1

        frame_count += 1

    cap.release()

    if smooth_frames > 20:
        return 75
    elif smooth_frames > 10:
        return 50
    else:
        return 25


# ---------------- ROUTES ----------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("media_file")
    caption = request.form.get("caption", "")

    if not file or file.filename == "":
        return "No file uploaded"

    if not allowed_file(file.filename):
        return "Invalid file type"

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    # ---------- IMAGE ----------
    if filename.lower().endswith(("png", "jpg", "jpeg")):
        try:
            img_score = image_forensic_score(filepath)
            meta_score = metadata_score(filepath)
            cap_score = caption_ai_score(caption)
            # prefer the advanced detector_model.predict; fallback to older analyze_image
            detector = None
            try:
                detector = detector_model.predict(filepath)
                detector_score = detector.get("score", 50)
            except Exception:
                detector = analyze_image(filepath)
                detector_score = detector.get("score", 50)

            # combine heuristics + detector score (weights tuned for demo)
            final_score = round(
                (img_score * 0.5) +
                (meta_score * 0.15) +
                (cap_score * 0.1) +
                (detector_score * 0.25),
                2
            )

            # prepare evidence artifacts (save to static/evidence/<name>/)
            name_no_ext = os.path.splitext(filename)[0]
            evidence_dir = os.path.join('static', 'evidence', name_no_ext)
            thumb_web, edges_web = save_thumbnail_and_edges(filepath, evidence_dir)

            logging.info(f"Processed image {filename} final_score={final_score}")

            return render_template(
                "success.html",
                media_type="Image",
                final_score=final_score,
                caption_score=cap_score,
                breakdown={
                    'image_forensic': img_score,
                    'metadata': meta_score,
                    'caption': cap_score,
                    'detector': detector_score
                },
                evidence={
                    'thumbnail': thumb_web,
                    'edges': edges_web,
                    'detector_detail': detector
                }
            )
        except Exception as e:
            logging.exception("Error processing image")
            return f"Error processing image: {e}", 500

    # ---------- VIDEO ----------
    else:
        try:
            video_score = video_forensic_score(filepath)
            cap_score = caption_ai_score(caption)

            # extract first frame and run image detector for additional signal
            frame_path = os.path.join(app.config["UPLOAD_FOLDER"], f"{filename}_frame.jpg")
            frame_file = extract_first_frame(filepath, frame_path)
            detector_score = 50
            detector_detail = None
            if frame_file:
                try:
                    detector_detail = detector_model.predict(frame_file)
                    detector_score = detector_detail.get("score", 50)
                except Exception:
                    detector_detail = analyze_image(frame_file)
                    detector_score = detector_detail.get("score", 50)

            final_score = round(
                (video_score * 0.6) +
                (cap_score * 0.1) +
                (detector_score * 0.3),
                2
            )

            # prepare evidence artifacts
            name_no_ext = os.path.splitext(filename)[0]
            evidence_dir = os.path.join('static', 'evidence', name_no_ext)
            thumb_web, edges_web = (None, None)
            if frame_file:
                thumb_web, edges_web = save_thumbnail_and_edges(frame_file, evidence_dir)

            logging.info(f"Processed video {filename} final_score={final_score}")

            return render_template(
                "success.html",
                media_type="Video",
                final_score=final_score,
                caption_score=cap_score,
                breakdown={
                    'video_forensic': video_score,
                    'caption': cap_score,
                    'detector': detector_score
                },
                evidence={
                    'thumbnail': thumb_web,
                    'edges': edges_web,
                    'detector_detail': detector_detail
                }
            )
        except Exception as e:
            logging.exception("Error processing video")
            return f"Error processing video: {e}", 500


# ---------------- RUN ----------------
if __name__ == "__main__":
    # bind to 0.0.0.0 so the app is reachable from Docker and other hosts
    app.run(debug=True, port=5002, host="0.0.0.0")
