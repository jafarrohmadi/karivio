"""
core/templating.py
Jinja2 environment for server-rendered pages. Templates live in /templates.

Autoescape is off on purpose: pages embed pre-built HTML fragments and inline JS/CSS.
Escape user-controlled values explicitly with the `e` filter ({{ value | e }}).
StrictUndefined makes a missing variable an error instead of silently rendering "".
"""
import os

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from core.config import settings

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")

_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=False,
    keep_trailing_newline=True,
    undefined=StrictUndefined,
    auto_reload=bool(getattr(settings, "dev_mode", False)),
)


def render_template(template_name: str, /, **context) -> str:
    return _env.get_template(template_name).render(**context)
