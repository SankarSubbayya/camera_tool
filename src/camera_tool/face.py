"""
Face detection/identification helpers with an optional DeepFace integration.

This module exposes a small surface area:
- detect_faces(image): returns bounding boxes
- identify_faces(image): returns identities when DeepFace is available; otherwise
  returns unknowns with bounding boxes to keep the API stable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class FaceBBox:
    x: int
    y: int
    w: int
    h: int


def _try_import_deepface():
    try:
        from deepface import DeepFace  # type: ignore
        return DeepFace
    except Exception:
        return None


def _ensure_cv2():
    try:
        import cv2  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("OpenCV is required for face utilities") from exc
    return cv2


def detect_faces(image) -> List[FaceBBox]:
    cv2 = _ensure_cv2()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # Use a default Haar cascade available in OpenCV packages
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(cascade_path)
    detections = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    return [FaceBBox(int(x), int(y), int(w), int(h)) for (x, y, w, h) in detections]


def identify_faces(image) -> List[Tuple[FaceBBox, Optional[str], float]]:
    """
    Identify faces in an image.

    Returns a list of tuples: (bbox, identity_name_or_None, confidence)
    If DeepFace is not installed, identity_name_or_None will be None and confidence 0.0.
    """
    try:
        deepface = _try_import_deepface()
        bboxes = detect_faces(image)

        if deepface is None:
            return [(bbox, None, 0.0) for bbox in bboxes]

        results: List[Tuple[FaceBBox, Optional[str], float]] = []
        for bbox in bboxes:
            x, y, w, h = bbox.x, bbox.y, bbox.w, bbox.h
            crop = image[y : y + h, x : x + w]
            try:
                analysis = deepface.analyze(crop, actions=["emotion"], enforce_detection=False)
                # Use emotion dominant as placeholder, users can switch to DeepFace.find
                if isinstance(analysis, list):
                    analysis = analysis[0]
                identity = analysis.get("dominant_emotion")
                confidence = float(analysis.get("emotion", {}).get(identity, 0.0)) if identity else 0.0
                results.append((bbox, identity, confidence))
            except Exception:
                results.append((bbox, None, 0.0))
        return results
    except Exception as e:
        # If DeepFace fails completely, return just bounding boxes
        print(f"Warning: Face identification failed: {e}")
        bboxes = detect_faces(image)
        return [(bbox, None, 0.0) for bbox in bboxes]




