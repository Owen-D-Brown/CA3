import time
from pydantic import BaseModel, Field, ValidationError, ConfigDict, EmailStr, field_validator, model_validator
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

class TeamStatsFilter(FilterModel):
    hp: int = Field(ge=0, le=32)
    attack: int = Field(ge=0, le=32)
    defense: int = Field(ge=0, le=32)
    special_attack: int = Field(ge=0, le=32)
    special_defense: int = Field(ge=0, le=32)
    speed: int = Field(ge=0, le=32)

    @model_validator(mode="after")
    def within_budget(self):
        total = self.hp + self.attack + self.defense + self.special_attack + self.special_defense + self.speed

        if total > 66:
            raise ValueError("stat budget overrun")
        return self

class TeamSlotFilter(FilterModel):
    slot_number: int = Field(ge=1, le=6)
    pokemon_id: int = Field(gt=0)
    ability_id: int = Field(gt=0)
    nature_id: int = Field(gt=0)
    moves: tuple[int, ...] = Field(min_length=1, max_length=4)
    stats: TeamStatsFilter

# We can't enforce move / ability legality here unfortunately, unless we want a filter touching the daos,
# So, we defer these checks to the service layer, and on an illegal entry, we bubble up an error from there.
# The post that hits this is a button that will have to await the response. So regardless of which layer catches it,
# We can serve the user an error where they are instead of a redirect or a lost failure.
class EditTeamPayloadFilter(FilterModel):
    slots: tuple[TeamSlotFilter, ...] = Field(max_length=6)

    @model_validator(mode="after")
    def validate_uniqueness(self):
        slot_numbers = [slot.slot_number for slot in self.slots]
        selected_pokemon_ids = [slot.pokemon_id for slot in self.slots]

        # duplicate slot nummbers
        if len(slot_numbers) != len(set(slot_numbers)):
            raise ValueError("duplicate slot numbers")
        if len(selected_pokemon_ids) != len(set(selected_pokemon_ids)):
            raise ValueError("duplicate pokemon ids")
        return self


def request_filter(model: type[FilterModel], source_type: str = "json", error_template: str | None = None, error_message: str | None = None, ):
    if source_type not in ("json", "form", "args"):
        raise ValueError(f"Unsupported source: {source_type}")

    def reject():
        if error_template is not None:
            return render_template(error_template, error=error_message), 400
        if source_type == "json":
            return {"error": error_message}, 400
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

            if not isinstance(payload, dict):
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
