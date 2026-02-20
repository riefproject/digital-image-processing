from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
import cv2
import numpy as np

from app.core.navigation import build_context
from app.core.paths import UPLOAD_DIR
from app.core.responses import error_response
from app.core.templating import render_template
from app.services.common import resolve_upload_or_cached_image, save_image
from app.services.week02 import match_histogram_color, save_histogram_image

router = APIRouter(prefix="/W02", tags=["W02"])


@router.get("/aritmatika", response_class=HTMLResponse)
async def arithmetic_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "aritmatika", "Operasi Aritmatika Citra", "Eksperimen tambah, kurang, max, min, dan inverse pada intensitas piksel.")
    context.update({"selected_operation": "add", "value": 50})
    return render_template(request, "weeks/w02/operation.html", context)


@router.post("/aritmatika", response_class=HTMLResponse)
async def arithmetic_process(
    request: Request,
    operation: str = Form(...),
    value: int = Form(50),
    cached_image_name: str = Form(""),
    file: UploadFile | None = File(None),
) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "arith_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("Unggah gambar terlebih dahulu.")

    scalar = np.full(image.shape, np.clip(value, 0, 255), dtype=np.uint8)
    if operation == "add":
        result = cv2.add(image, scalar)
    elif operation == "subtract":
        result = cv2.subtract(image, scalar)
    elif operation == "max":
        result = np.maximum(image, scalar)
    elif operation == "min":
        result = np.minimum(image, scalar)
    else:
        result = cv2.bitwise_not(image)
    context = build_context(request, "W02", "aritmatika", "Operasi Aritmatika Citra", "Eksperimen tambah, kurang, max, min, dan inverse pada intensitas piksel.")
    context.update({
        "original_path": original_path,
        "original_name": original_name,
        "result_path": save_image(result, UPLOAD_DIR, "arith_result"),
        "operation": operation,
        "selected_operation": operation,
        "value": value,
    })
    return render_template(request, "weeks/w02/operation.html", context)


@router.get("/logika", response_class=HTMLResponse)
async def logic_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "logika", "Operasi Logika Citra", "Uji operasi NOT, AND, dan XOR menggunakan satu atau dua citra.")
    context.update({"cached_file1_name": "", "cached_file2_name": "", "selected_operation": "not"})
    return render_template(request, "weeks/w02/logic.html", context)


@router.post("/logika", response_class=HTMLResponse)
async def logic_process(
    request: Request,
    operation: str = Form(...),
    cached_file1_name: str = Form(""),
    cached_file2_name: str = Form(""),
    file1: UploadFile | None = File(None),
    file2: UploadFile | None = File(None),
) -> HTMLResponse:
    image1, original_path, file1_name = await resolve_upload_or_cached_image(file1, cached_file1_name, UPLOAD_DIR, "logic_original", cv2.IMREAD_COLOR)
    if image1 is None:
        return error_response("Gambar pertama tidak valid.")
    if operation == "not":
        result = cv2.bitwise_not(image1)
        file2_name = cached_file2_name
    else:
        image2, _, file2_name = await resolve_upload_or_cached_image(file2, cached_file2_name, UPLOAD_DIR, "logic_secondary", cv2.IMREAD_COLOR)
        if image2 is None:
            return error_response("Operasi AND dan XOR memerlukan dua gambar.")
        image2 = cv2.resize(image2, (image1.shape[1], image1.shape[0]))
        result = cv2.bitwise_and(image1, image2) if operation == "and" else cv2.bitwise_xor(image1, image2)
    context = build_context(request, "W02", "logika", "Operasi Logika Citra", "Uji operasi NOT, AND, dan XOR menggunakan satu atau dua citra.")
    context.update({
        "original_path": original_path,
        "result_path": save_image(result, UPLOAD_DIR, "logic_result"),
        "operation": operation,
        "selected_operation": operation,
        "cached_file1_name": file1_name,
        "cached_file2_name": file2_name,
    })
    return render_template(request, "weeks/w02/logic.html", context)


@router.get("/grayscale", response_class=HTMLResponse)
async def grayscale_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "grayscale", "Konversi Grayscale", "Ubah citra berwarna menjadi grayscale untuk analisis intensitas.")
    context.update({"submit_label": "Konversi ke Grayscale", "cached_image_name": ""})
    return render_template(request, "shared/single_transform.html", context)


@router.post("/grayscale", response_class=HTMLResponse)
async def grayscale_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "gray_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    context = build_context(request, "W02", "grayscale", "Konversi Grayscale", "Ubah citra berwarna menjadi grayscale untuk analisis intensitas.")
    context.update({"submit_label": "Konversi ke Grayscale", "original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "gray_result"), "cached_image_name": original_name})
    return render_template(request, "shared/single_transform.html", context)


@router.get("/histogram", response_class=HTMLResponse)
async def histogram_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "histogram", "Histogram Citra", "Bangkitkan histogram grayscale dan RGB dari citra yang diunggah.")
    context["cached_image_name"] = ""
    return render_template(request, "weeks/w02/histogram.html", context)


@router.post("/histogram", response_class=HTMLResponse)
async def histogram_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, image_path, image_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "hist_source", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    context = build_context(request, "W02", "histogram", "Histogram Citra", "Bangkitkan histogram grayscale dan RGB dari citra yang diunggah.")
    context.update({"image_path": image_path, "gray_hist_path": save_histogram_image(image, "gray"), "color_hist_path": save_histogram_image(image, "color"), "cached_image_name": image_name})
    return render_template(request, "weeks/w02/histogram.html", context)


@router.get("/equalisasi", response_class=HTMLResponse)
async def equalize_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "equalisasi", "Histogram Equalization", "Tingkatkan kontras citra grayscale menggunakan equalisasi histogram.")
    context.update({"submit_label": "Equalize Histogram", "cached_image_name": ""})
    return render_template(request, "shared/single_transform.html", context)


@router.post("/equalisasi", response_class=HTMLResponse)
async def equalize_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "equalize_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    result = cv2.equalizeHist(gray)
    context = build_context(request, "W02", "equalisasi", "Histogram Equalization", "Tingkatkan kontras citra grayscale menggunakan equalisasi histogram.")
    context.update({"submit_label": "Equalize Histogram", "original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "equalize_result"), "cached_image_name": original_name})
    return render_template(request, "shared/single_transform.html", context)


@router.get("/spesifikasi", response_class=HTMLResponse)
async def specification_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "spesifikasi", "Histogram Specification", "Cocokkan distribusi histogram citra utama terhadap citra referensi.")
    context.update({"cached_file_name": "", "cached_ref_name": ""})
    return render_template(request, "weeks/w02/specification.html", context)


@router.post("/spesifikasi", response_class=HTMLResponse)
async def specification_process(
    request: Request,
    cached_file_name: str = Form(""),
    cached_ref_name: str = Form(""),
    file: UploadFile | None = File(None),
    ref_file: UploadFile | None = File(None),
) -> HTMLResponse:
    source, source_path, source_name = await resolve_upload_or_cached_image(file, cached_file_name, UPLOAD_DIR, "spec_source", cv2.IMREAD_COLOR)
    reference, reference_path, reference_name = await resolve_upload_or_cached_image(ref_file, cached_ref_name, UPLOAD_DIR, "spec_reference", cv2.IMREAD_COLOR)
    if source is None or reference is None:
        return error_response("Gambar utama atau referensi tidak valid.")
    reference = cv2.resize(reference, (source.shape[1], source.shape[0]))
    result = match_histogram_color(source, reference)
    context = build_context(request, "W02", "spesifikasi", "Histogram Specification", "Cocokkan distribusi histogram citra utama terhadap citra referensi.")
    context.update({"source_path": source_path, "reference_path": reference_path, "result_path": save_image(result, UPLOAD_DIR, "spec_result"), "cached_file_name": source_name, "cached_ref_name": reference_name})
    return render_template(request, "weeks/w02/specification.html", context)


@router.get("/statistik", response_class=HTMLResponse)
async def statistics_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W02", "statistik", "Statistik Citra", "Hitung rata-rata intensitas, standar deviasi, minimum, dan maksimum citra grayscale.")
    context["cached_image_name"] = ""
    return render_template(request, "weeks/w02/statistics.html", context)


@router.post("/statistik", response_class=HTMLResponse)
async def statistics_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, image_path, image_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "stats", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    context = build_context(request, "W02", "statistik", "Statistik Citra", "Hitung rata-rata intensitas, standar deviasi, minimum, dan maksimum citra grayscale.")
    context.update({"image_path": image_path, "mean_intensity": round(float(np.mean(gray)), 3), "std_deviation": round(float(np.std(gray)), 3), "min_intensity": int(np.min(gray)), "max_intensity": int(np.max(gray)), "cached_image_name": image_name})
    return render_template(request, "weeks/w02/statistics.html", context)
