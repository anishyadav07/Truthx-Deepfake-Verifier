"""
Model wrapper for image analysis.
- If PyTorch is available, a user can enable a proper model here.
- Otherwise this module falls back to a lightweight heuristic based on image features.

Provides:
- DetectorModel class with `predict(image_path)` returning {"score": 0-100, "detail": ...}
"""

import os
import cv2
import numpy as np
import logging

try:
    import torch
    TORCH_AVAILABLE = True
except Exception:
    TORCH_AVAILABLE = False


class DetectorModel:
    def __init__(self, use_torch=False):
        self.use_torch = use_torch and TORCH_AVAILABLE
        if self.use_torch:
            logging.info("Torch available — you can load a deep model here (not configured).")
            # Placeholder: user can load a trained model here
            self.model = None
        else:
            logging.info("Torch not available or disabled — using fallback heuristic model.")
            self.model = None

    def predict(self, image_path):
        """Return a score (0-100) indicating likelihood of AI-generation.
        Uses a simple heuristic: Laplacian variance (noise) and JPEG artifacts.
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                return {"score": 50, "detail": "could not read image"}

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            lap = cv2.Laplacian(gray, cv2.CV_64F).var()

            # normalize lap variance into 0-100 (example mapping)
            # lower variance => smoother => more likely AI generated
            score = 0
            if lap > 120:
                score = 20
            elif lap > 60:
                score = 45
            else:
                score = 75

            # simple artifact check: estimate JPEG compression by edge energy
            edges = cv2.Canny(gray, 100, 200)
            edge_density = edges.sum() / (edges.shape[0]*edges.shape[1])
            if edge_density < 0.02:
                score = min(95, score + 5)

            return {"score": float(score), "detail": "heuristic"}
        except Exception as e:
            logging.exception("Model predict error")
            return {"score": 50, "detail": f"error: {e}"}


if __name__ == "__main__":
    # quick smoke test for the wrapper
    model = DetectorModel()
    print(model.predict(os.path.join('..','uploads','example.jpg')))
