from __future__ import annotations

import statistics
from pathlib import Path


def detect_face_center_x(
    video_path: str | Path,
    start_ms: int,
    end_ms: int,
    *,
    sample_count: int = 8,
) -> float:
    """Sample frames in [start_ms, end_ms] and return median normalized face center X (0.0..1.0).

    Falls back to 0.5 (center) if OpenCV cannot open the video or no face is detected.
    """
    try:
        import cv2
    except Exception:
        return 0.5

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return 0.5

    try:
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(cascade_path)
        if detector.empty():
            return 0.5

        span = max(200, end_ms - start_ms)
        step = span / max(1, sample_count)
        centers: list[float] = []

        for i in range(sample_count):
            t_ms = start_ms + int((i + 0.5) * step)
            cap.set(cv2.CAP_PROP_POS_MSEC, float(t_ms))
            ok, frame = cap.read()
            if not ok or frame is None:
                continue
            h, w = frame.shape[:2]
            if w <= 0 or h <= 0:
                continue

            # Downscale for fast detection
            scale = min(1.0, 640.0 / float(w))
            small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1.0 else frame
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(40, 40))
            if len(faces) > 0:
                # Pick largest face in frame
                fx, fy, fw, fh = max(faces, key=lambda r: int(r[2]) * int(r[3]))
                sw = small.shape[1]
                cx = (fx + fw / 2.0) / float(sw)
                centers.append(max(0.15, min(0.85, cx)))

        if not centers:
            return 0.5
        return round(float(statistics.median(centers)), 4)
    finally:
        cap.release()
