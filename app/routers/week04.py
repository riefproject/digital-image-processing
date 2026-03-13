from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
import cv2
import numpy as np

from app.core.navigation import build_context
from app.core.paths import UPLOAD_DIR
from app.core.responses import error_response
from app.core.templating import render_template
from app.services.common import decode_data_url_to_image, read_upload_image, resolve_upload_or_cached_image, save_image
from app.services.week04 import add_salt_and_pepper_noise, dataset_summary, detect_and_save_face, save_processed_face_variants

router = APIRouter(prefix="/W04", tags=["W04"])


@router.get("/dataset-wajah", response_class=HTMLResponse)
async def face_dataset_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W04", "dataset-wajah", "Dataset Wajah via Browser", "Gunakan webcam browser atau unggah frame untuk mendeteksi wajah dan menyimpannya ke dataset.")
    context.update({"people": dataset_summary(), "cached_upload_name": ""})
    return render_template(request, "weeks/w04/face_dataset.html", context)


@router.post("/dataset-wajah", response_class=HTMLResponse)
async def face_dataset_capture(request: Request, person_name: str = Form(...), image_data: str = Form(""), cached_upload_name: str = Form(""), upload_file: UploadFile | None = File(None)) -> HTMLResponse:
    person_slug = person_name.strip().replace(" ", "_")
    if not person_slug:
        return error_response("Nama orang wajib diisi.")
    frame = decode_data_url_to_image(image_data)
    cached_name = ""
    if frame is None and upload_file is not None and upload_file.filename:
        frame, _, cached_name = await resolve_upload_or_cached_image(upload_file, "", UPLOAD_DIR, "face_dataset_upload", cv2.IMREAD_COLOR)
    elif frame is None and cached_upload_name:
        frame, _, cached_name = await resolve_upload_or_cached_image(None, cached_upload_name, UPLOAD_DIR, "face_dataset_upload", cv2.IMREAD_COLOR)
    if frame is None:
        return error_response("Ambil gambar dari webcam atau unggah file terlebih dahulu.")
    capture_result = detect_and_save_face(frame, person_slug)
    context = build_context(request, "W04", "dataset-wajah", "Dataset Wajah via Browser", "Gunakan webcam browser atau unggah frame untuk mendeteksi wajah dan menyimpannya ke dataset.")
    context.update({"people": dataset_summary(), "cached_upload_name": cached_name})
    if capture_result is None:
        context["error_message"] = "Wajah tidak terdeteksi. Posisikan wajah lebih jelas lalu coba lagi."
    else:
        context.update(capture_result)
        context["success_message"] = f"Wajah untuk {person_slug} berhasil disimpan."
    return render_template(request, "weeks/w04/face_dataset.html", context)


@router.get("/pengolahan-wajah", response_class=HTMLResponse)
async def face_processing_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W04", "pengolahan-wajah", "Noise, Denoise, dan Sharpen", "Tambahkan salt and pepper noise, hilangkan noise dengan median blur, lalu lakukan sharpening.")
    context.update({"cached_image_name": "", "person_name": "umum"})
    return render_template(request, "weeks/w04/face_processing.html", context)


@router.post("/pengolahan-wajah", response_class=HTMLResponse)
async def face_processing_process(request: Request, person_name: str = Form("umum"), cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "face_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    noisy = add_salt_and_pepper_noise(image)
    denoised = cv2.medianBlur(noisy, 3)
    sharpened = cv2.filter2D(denoised, -1, np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32))
    save_processed_face_variants(person_name, image, noisy, denoised, sharpened)
    context = build_context(request, "W04", "pengolahan-wajah", "Noise, Denoise, dan Sharpen", "Tambahkan salt and pepper noise, hilangkan noise dengan median blur, lalu lakukan sharpening.")
    context.update({"original_path": original_path, "noisy_path": save_image(noisy, UPLOAD_DIR, "face_noisy"), "denoised_path": save_image(denoised, UPLOAD_DIR, "face_denoised"), "sharpened_path": save_image(sharpened, UPLOAD_DIR, "face_sharpened"), "person_name": person_name, "cached_image_name": original_name})
    return render_template(request, "weeks/w04/face_processing.html", context)
