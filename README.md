# E-Raksha — Deepfake Verifier (E-Raksha Hackathon)

This project is a lightweight demo for the E-Raksha Hackathon (Cybersecurity track).
It provides heuristic analysis to flag likely AI-generated or manipulated images/videos using simple forensics, metadata checks and caption analysis.

## Notes for environments without ffmpeg
## Features
- Image/video upload via web UI
- Forensic heuristics (noise / Laplacian analysis)
- Metadata (EXIF) checks
- Caption analysis (optional)
- Animated modern UI for presentation at the hackathon

## Quick start (macOS / Linux)
1. Create a virtual environment and activate it:

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python app.py
```

4. Open http://127.0.0.1:5002 in your browser.

### Dependencies for preprocessing
This repo uses `ffmpeg` for audio extraction and Python packages for spectrogram generation. Install ffmpeg on macOS:

```bash
brew install ffmpeg
```

If you cannot install `ffmpeg` you can run preprocessing without audio/spectrograms:

```bash
python scripts/preprocess.py --input data/demo --output outputs --frame-skip 30 --no-audio
```

Then install Python dependencies:

```bash
pip install -r requirements.txt
```

### Run with Docker (recommended for demos)
1. Build the image:

```bash
docker build -t e-raksha-demo .
```

2. Run the container:

```bash
docker run -p 5002:5002 e-raksha-demo
```

Visit http://127.0.0.1:5002

## Notes for Hackathon
- This tool is heuristic and educational — do not treat outputs as definitive evidence.
- The `transformers` model used for caption analysis may be heavy; consider removing or replacing it for hackathon demo if environment resources are limited.

## Files of interest
- `app.py` — Flask app and scoring logic
- `templates/` — HTML templates and UI
- `static/` — CSS and JS for animations and interactivity
- `ai/image_detector.py` — placeholder detector that can be integrated into scoring

## Next suggestions (optional)
- Integrate `ai/image_detector.py` to augment scoring
- Replace transformer-based caption scoring with a lightweight heuristic for demo machines
- Replace transformer-based caption scoring with a lightweight heuristic for demo machines (implemented in this repo to speed demo setup).
- Add logging and error handling for production readiness
- Add a `/health` endpoint for basic monitoring and logging via `python logging` (implemented).

## Detailed next-steps & suggestions for the hackathon demo
- Replace the heavy `transformers` caption model with a lightweight heuristic or simple rule-based scorer to avoid large downloads and speed up demos.
- Integrate `ai/image_detector.py` into `app.py` so its returned `score` and `risk` can be combined with the existing forensic and metadata checks.
- Add stronger input validation and error handling around file parsing (Pillow / OpenCV) so runtime errors surface in logs instead of failing silently.
- Add logging (`python logging`) and a `/health` endpoint to make the service easier to monitor during the demo.
- Create a small Dockerfile for reproducible demos and to ensure the environment on the demo machine matches your development environment.
- Prepare a 1-slide summary and a 2-minute demo script highlighting: upload → analysis steps → what the score means → limitations and mitigation steps.

These additions will make the tool more robust for the E-Raksha Hackathon presentation and simplify deployment on demo machines.

---
Good luck at E-Raksha Hackathon — let me know if you want slides, a short demo script, or a Dockerfile next.
