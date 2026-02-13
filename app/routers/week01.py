from fastapi import APIRouter, File, Form, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
import cv2

from app.core.navigation import build_context
from app.core.responses import error_response
from app.core.templating import render_template
from app.core.paths import UPLOAD_DIR
from app.services.common import resolve_upload_or_cached_image
from app.services.week01 import image_stats, preview_matrix

router = APIRouter(prefix="/W01", tags=["W01"])


@router.get("/rgb", response_class=HTMLResponse)
async def rgb_form(request: Request) -> HTMLResponse:
    context = build_context(request, "W01", "rgb", "Array RGB Citra", "Unggah citra untuk melihat dimensi, channel RGB, dan cuplikan matriks piksel.")
    context["cached_image_name"] = ""
    return render_template(request, "weeks/w01/rgb.html", context)


@router.post("/rgb", response_class=HTMLResponse)
async def rgb_process(request: Request, cached_image_name: str = Form(""), file: UploadFile | None = File(None)) -> HTMLResponse:
    image, saved_image_path, saved_image_name = await resolve_upload_or_cached_image(file, cached_image_name, UPLOAD_DIR, "rgb", cv2.IMREAD_COLOR)
    if image is None:
        return error_response("File gambar tidak valid.")
    b_channel, g_channel, r_channel = cv2.split(image)
    context = build_context(request, "W01", "rgb", "Array RGB Citra", "Unggah citra untuk melihat dimensi, channel RGB, dan cuplikan matriks piksel.")
    context.update({
        "image_path": saved_image_path,
        "image_name": saved_image_name,
        "cached_image_name": saved_image_name,
        "stats": image_stats(image),
        "rgb_preview": {"R": preview_matrix(r_channel), "G": preview_matrix(g_channel), "B": preview_matrix(b_channel)},
    })
    return render_template(request, "weeks/w01/rgb.html", context)


@router.get("/rgb-tile")
async def rgb_tile(
    image_name: str = Query(...),
    channel: str = Query(..., pattern="^[RGB]$"),
    row_start: int = Query(0, ge=0),
    col_start: int = Query(0, ge=0),
    rows: int = Query(1, ge=1, le=256),
    cols: int = Query(1, ge=1, le=256),
) -> JSONResponse:
    safe_name = Path(image_name).name
    image_path = (UPLOAD_DIR / safe_name).resolve()
    try:
        image_path.relative_to(UPLOAD_DIR.resolve())
    except ValueError:
        return JSONResponse({"error": "Path gambar tidak valid."}, status_code=400)

    image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if image is None:
        return JSONResponse({"error": "Gambar tidak ditemukan."}, status_code=404)

    b_channel, g_channel, r_channel = cv2.split(image)
    selected = {"R": r_channel, "G": g_channel, "B": b_channel}[channel]
    tile = selected[row_start:row_start + rows, col_start:col_start + cols].astype(int).tolist()

    return JSONResponse({
        "channel": channel,
        "row_start": row_start,
        "col_start": col_start,
        "rows": len(tile),
        "cols": len(tile[0]) if tile else 0,
        "values": tile,
    })
