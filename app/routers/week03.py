from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
import cv2

from app.core.navigation import build_context
from app.core.paths import UPLOAD_DIR
from app.core.responses import error_response
from app.core.templating import render_template
from app.services.common import resolve_upload_or_cached_image, save_image
from app.services.week03 import apply_convolution, apply_frequency_filter, apply_zero_padding, fourier_spectrum, reduce_periodic_noise

router = APIRouter(prefix="/W03", tags=["W03"])


@router.get("/konvolusi", response_class=HTMLResponse)
async def convolution_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W03", "konvolusi", "Konvolusi Kernel", "Terapkan kernel average, sharpen, atau edge detection pada citra.")
    context.update({"cached_image_name": "", "kernel_type": "average"})
    return render_template(request, "weeks/w03/convolution.html", context)


@router.post("/konvolusi", response_class=HTMLResponse)
async def convolution_process(request: Request, kernel_type: str = Form(...), cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "conv_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = apply_convolution(image, kernel_type)
    context = build_context(request, "W03", "konvolusi", "Konvolusi Kernel", "Terapkan kernel average, sharpen, atau edge detection pada citra.")
    context.update({"original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "conv_result"), "kernel_type": kernel_type, "cached_image_name": original_name})
    return render_template(request, "weeks/w03/convolution.html", context)


@router.get("/padding", response_class=HTMLResponse)
async def padding_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W03", "padding", "Zero Padding", "Tambahkan batas nol di sekeliling citra untuk memahami efek padding.")
    context.update({"cached_image_name": "", "padding_size": 20})
    return render_template(request, "weeks/w03/padding.html", context)


@router.post("/padding", response_class=HTMLResponse)
async def padding_process(request: Request, padding_size: int = Form(20), cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "pad_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = apply_zero_padding(image, max(1, min(padding_size, 100)))
    context = build_context(request, "W03", "padding", "Zero Padding", "Tambahkan batas nol di sekeliling citra untuk memahami efek padding.")
    context.update({"original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "pad_result"), "padding_size": padding_size, "cached_image_name": original_name})
    return render_template(request, "weeks/w03/padding.html", context)


@router.get("/filter", response_class=HTMLResponse)
async def filter_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W03", "filter", "Low / High / Band Pass", "Bandingkan efek smoothing, penajaman, dan kombinasi pass filter.")
    context.update({"cached_image_name": "", "filter_type": "low"})
    return render_template(request, "weeks/w03/filter.html", context)


@router.post("/filter", response_class=HTMLResponse)
async def filter_process(request: Request, filter_type: str = Form(...), cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "filter_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = apply_frequency_filter(image, filter_type)
    context = build_context(request, "W03", "filter", "Low / High / Band Pass", "Bandingkan efek smoothing, penajaman, dan kombinasi pass filter.")
    context.update({"original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "filter_result"), "filter_type": filter_type, "cached_image_name": original_name})
    return render_template(request, "weeks/w03/filter.html", context)


@router.get("/fourier", response_class=HTMLResponse)
async def fourier_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W03", "fourier", "Fourier Transform", "Lihat magnitude spectrum citra untuk memahami representasi domain frekuensi.")
    context.update({"submit_label": "Generate Spectrum", "cached_image_name": ""})
    return render_template(request, "shared/single_transform.html", context)


@router.post("/fourier", response_class=HTMLResponse)
async def fourier_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "fourier_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = fourier_spectrum(image)
    context = build_context(request, "W03", "fourier", "Fourier Transform", "Lihat magnitude spectrum citra untuk memahami representasi domain frekuensi.")
    context.update({"submit_label": "Generate Spectrum", "original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "fourier_result"), "cached_image_name": original_name})
    return render_template(request, "shared/single_transform.html", context)


@router.get("/reduksi-noise-periodik", response_class=HTMLResponse)
async def periodic_noise_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W03", "reduksi-noise-periodik", "Reduksi Noise Periodik", "Gunakan notch reject sederhana pada domain frekuensi untuk menekan noise periodik.")
    context.update({"cached_image_name": "", "radius": 10, "offset": 35})
    return render_template(request, "weeks/w03/periodic_noise.html", context)


@router.post("/reduksi-noise-periodik", response_class=HTMLResponse)
async def periodic_noise_process(request: Request, radius: int = Form(10), offset: int = Form(35), cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, original_path, original_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "periodic_original", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    result = reduce_periodic_noise(image, max(2, min(radius, 40)), max(10, min(offset, 120)))
    context = build_context(request, "W03", "reduksi-noise-periodik", "Reduksi Noise Periodik", "Gunakan notch reject sederhana pada domain frekuensi untuk menekan noise periodik.")
    context.update({"original_path": original_path, "result_path": save_image(result, UPLOAD_DIR, "periodic_result"), "radius": radius, "offset": offset, "cached_image_name": original_name})
    return render_template(request, "weeks/w03/periodic_noise.html", context)
