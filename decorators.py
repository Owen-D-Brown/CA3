import re
from typing import Any, Literal
from pydantic import BaseModel, Field, ValidationError, create_model, ConfigDict, EmailStr
from flask import session, redirect, url_for, request, abort, render_template
from functools import wraps

from app_logging import AppLogger

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,32}$")

wrapper_logger = AppLogger(__name__)

class FilterModel(BaseModel):
    model_config =  ConfigDict(extra="forbid")

class LoginPayloadFilter(FilterModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

class SignupPayloadFilter(FilterModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)
    email: EmailStr = Field(max_length=254)

def request_filter(
    model: type[FilterModel],
    source_type: str = "json",
    error_template: str | None = None,
    error_message: str | None = None,
):
    if source_type not in ("json", "form", "args"):

        raise ValueError(f"Unsupported source: {source_type}")

    def reject():
        if error_template is not None:
            return render_template(error_template, error=error_message), 400
        abort(400)

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            match source_type:
                case "json":
                    payload = request.get_json(silent=True)
                case "form":
                    payload = request.form.to_dict(flat=True)
                case _:
                    payload = request.args.to_dict(flat=True)

            if payload is None:
                wrapper_logger.warning("post request body empty. method=%s path=%s source_ip = %s",
                                       request.method,
                                       request.path,
                                       request.remote_addr
                                       )
                return reject()


            try:
                kwargs["payload"] = model.model_validate(payload)
            except ValidationError:
                wrapper_logger.warning("post request format failed. method=%s path=%s source_ip = %s payload = %s",
                                       request.method,
                                       request.path,
                                       request.remote_addr,
                                       payload.get("username")
                                       )
                return reject()

            return func(*args, **kwargs)
        return wrapper
    return decorator