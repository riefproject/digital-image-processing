from fastapi.templating import Jinja2Templates

from app.core.paths import TEMPLATES_DIR

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def render_template(request, name: str, context: dict):
    return templates.TemplateResponse(request, name, context)