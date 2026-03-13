from uuid import uuid4

import cv2
import numpy as np

from app.core.paths import CAPTURE_DIR, DATASET_DIR, PROCESSED_DIR
from app.services.common import save_image

FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def add_salt_and_pepper_noise(image: np.ndarray, amount: float = 0.03) -> np.ndarray:
    noisy = image.copy()
    total = image.shape[0] * image.shape[1]
    salt = int(total * amount / 2)
    pepper = int(total * amount / 2)
    noisy[np.random.randint(0, image.shape[0], salt), np.random.randint(0, image.shape[1], salt)] = 255
    noisy[np.random.randint(0, image.shape[0], pepper), np.random.randint(0, image.shape[1], pepper)] = 0
    return noisy


def dataset_summary() -> list[dict]:
    people = []
    for person_dir in sorted(DATASET_DIR.iterdir()):
        if person_dir.is_dir():
            people.append({"name": person_dir.name, "count": len(list(person_dir.glob("*")))})
    return people


def detect_and_save_face(frame: np.ndarray, person_name: str) -> dict | None:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = FACE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    if len(faces) == 0:
        return None
    x, y, w, h = faces[0]
    face = frame[y : y + h, x : x + w]
    person_dir = DATASET_DIR / person_name
    person_dir.mkdir(parents=True, exist_ok=True)
    saved_name = f"face_{uuid4().hex}.png"
    cv2.imwrite(str(person_dir / saved_name), face)
    annotated = frame.copy()
    cv2.rectangle(annotated, (x, y), (x + w, y + h), (14, 165, 233), 2)
    return {
        "saved_face_path": str((person_dir / saved_name).relative_to(DATASET_DIR.parent)).replace("\\", "/"),
        "preview_path": save_image(annotated, CAPTURE_DIR, "capture"),
        "total_images": len(list(person_dir.glob("*"))),
    }


def save_processed_face_variants(person_name: str, original: np.ndarray, noisy: np.ndarray, denoised: np.ndarray, sharpened: np.ndarray) -> None:
    output_person_dir = PROCESSED_DIR / person_name.strip().replace(" ", "_")
    output_person_dir.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_person_dir / f"original_{uuid4().hex}.png"), original)
    cv2.imwrite(str(output_person_dir / f"noisy_{uuid4().hex}.png"), noisy)
    cv2.imwrite(str(output_person_dir / f"denoised_{uuid4().hex}.png"), denoised)
    cv2.imwrite(str(output_person_dir / f"sharpened_{uuid4().hex}.png"), sharpened)