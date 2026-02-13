from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from app.core.navigation import WEEKS
from app.core.paths import STATIC_DIR
from app.core.templating import render_template
from app.routers import week01, week02, week03, week04


def create_app() -> FastAPI:
    app = FastAPI(title="PCD FastAPI Lab")
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def landing_page(request: Request):
        context = {
            "request": request,
            "weeks": WEEKS,
            "page_title": "Landing Page",
        }
        return render_template(request, "landing.html", context)

    app.include_router(week01.router)
    app.include_router(week02.router)
    app.include_router(week03.router)
    app.include_router(week04.router)
    return app


app = create_app()