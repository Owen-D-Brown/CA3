import time
from pydantic import BaseModel, Field, ValidationError, ConfigDict, EmailStr, field_validator
from flask import request, abort, render_template, current_app
from functools import wraps

from .app_logging import AppLogger
from .password_validator import is_common_password

wrapper_logger = AppLogger(__name__)

class FilterModel(BaseModel):
    model_config =  ConfigDict(extra="forbid")

class UsernameFilterModel(FilterModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-zA-Z0-9_]+$")

    # Runs on username after validation, keeping case insensitivity controller-onwards
    @field_validator("username")
    @classmethod
    def normalise_username(cls, value: str) -> str:
        return value.lower()



class LoginPayloadFilter(UsernameFilterModel):
    password: str = Field(min_length=15, max_length=128)

class SignupPayloadFilter(UsernameFilterModel):
    password: str = Field(min_length=15, max_length=128)
    email: EmailStr = Field(max_length=254)
    @field_validator("password")
    @classmethod
    def reject_common_password(cls, password: str) -> str:
        if is_common_password(password):
            raise ValueError("common password")
        return password

def request_filter(model: type[FilterModel], source_type: str = "json", error_template: str | None = None, error_message: str | None = None, ):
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

            # CSRF library wraps dangerous endpoints in a @before_request decorator,
            # So at this point CSRF validation has succeeded, so we can pop the token
            payload.pop("csrf_token", None)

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

def rate_limiter(name, error_template, message):

    def reject():
        if error_template is not None:
            return render_template(error_template, error=message), 429
        abort(400)

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            limiter = current_app.extensions["rate_limiters"][name]

            client_ip = request.remote_addr or "unknown ip"
            if not limiter.allow(client_ip, time.monotonic()):
                wrapper_logger.warning("%s_rate_limited source_ip=%s", name, client_ip)
                return reject()
            return func(*args, **kwargs)
        return wrapper
    return decorator
