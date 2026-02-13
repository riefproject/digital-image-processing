from fastapi.responses import HTMLResponse


def error_response(message: str, status_code: int = 400) -> HTMLResponse:
    return HTMLResponse(f"<h2>{message}</h2>", status_code=status_code)