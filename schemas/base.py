"""
schemas/base.py
Shared building blocks for request models.

Models are lenient on purpose: unknown fields are ignored and null becomes an
empty string, so existing clients (web dashboard, Chrome/Firefox extension)
keep working while wrong types are rejected at the boundary instead of
crashing inside handlers.
"""
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict


def _none_to_empty(value):
    return "" if value is None else value


Text = Annotated[str, BeforeValidator(_none_to_empty)]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="ignore")


def _scalar_to_text(value):
    if value is None:
        return ""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return value


# Like Text, but also accepts numbers (e.g. portal job ids sent as integers).
Scalar = Annotated[str, BeforeValidator(_scalar_to_text)]
