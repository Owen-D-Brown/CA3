import secrets
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from flask import Flask, Blueprint, current_app, session, request, render_template, redirect, url_for, abort
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.pokemon_team_maker.models.dto.edit_team_dtos import EditTeamInputDTO, PokemonStatBlockDTO, TeamSlotInputDTO
from src.pokemon_team_maker.models.user_model import User
from src.pokemon_team_maker.repositories.edit_team_repository import EditTeamRepository
from src.pokemon_team_maker.services.edit_team_service import EditTeamService, SaveStatus
from .decorators import request_filter, rate_limiter, LoginPayloadFilter, SignupPayloadFilter, EditTeamPayloadFilter
from .session_auth import login_user, logout_user, login_required
from .app_logging import AppLogger
from .rate_limiter import RateLimiter
from .repositories.login_attempts_repository import LoginRepository
from .repositories.team_pokemon_repository import TeamPokemonRepository
from .repositories.users_repository import UsersRepository
from .services.auth_service import AuthService, AuthStatus, RegisterStatus
from .services.user_profile_service import UserProfileService, UserStatus

bp = Blueprint("main", __name__)
logger = AppLogger("pokemon_team_maker")
csrf = CSRFProtect()




def create_app(database_url: str = "sqlite:///database.db", signup_attempts: int = 5, signup_window_seconds: float = 300.0, login_attempts: int = 5, login_window_seconds: float = 60.0) -> Flask:
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    engine = create_engine(database_url)
    app.extensions["session_factory"] = sessionmaker(bind=engine, expire_on_commit=False)
    app.extensions["rate_limiters"] = {
        "signup": RateLimiter(signup_attempts, signup_window_seconds),
        "login": RateLimiter(login_attempts, login_window_seconds)
    }
    app.extensions["daos"] = {
        "user_dao": UsersRepository(),
        "login_dao": LoginRepository(),
        "team_dao": TeamPokemonRepository(),
        "edit_team_dao": EditTeamRepository()
    }
    app.extensions["auth_service"] = AuthService(
        app.extensions["daos"]["user_dao"],
        app.extensions["daos"]["login_dao"]
    )
    app.extensions["profile_service"] = UserProfileService(
        app.extensions["daos"]["user_dao"], app.extensions["daos"]["team_dao"]
    )
    app.extensions["edit_team_service"] = EditTeamService(
        app.extensions["daos"]["edit_team_dao"]
    )
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    #app.config["SESSION_COOKIE_SECURE"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    csrf.init_app(app)
    app.register_blueprint(bp)
    return app


@bp.get("/")
def landing_page():
    return render_template("landing.html")

@bp.get("/team/edit")
@login_required
def edit_team():
    user_id = session["user_id"]
    SessionLocal = current_app.extensions["session_factory"]
    edit_team_service = current_app.extensions["edit_team_service"]

    with SessionLocal() as db_session:
        edit_team_slots = edit_team_service.get_edit_team(db_session, user_id)

    return render_template("edit_team.html", view=edit_team_slots)

@bp.get("/team/edit/pokemon/<int:pokemon_id>")
@login_required
def get_team_pokemon(pokemon_id):
    SessionLocal = current_app.extensions["session_factory"]
    edit_team_service = current_app.extensions["edit_team_service"]
    with SessionLocal() as db_session:
            dto = edit_team_service.get_pokemon_dto(db_session, pokemon_id)
    if dto is None:
        return {"error": "Pokemon not found."}, 404
    return asdict(dto)

@bp.get("/view/<username>")
def get_view_user_team(username):
    SessionLocal = current_app.extensions["session_factory"]
    profile_service = current_app.extensions["profile_service"]
    with SessionLocal() as db_session:
        result, user = profile_service.get_by_username(db_session, username)
        match result.status:
            case UserStatus.INVALID:
                abort(403)
            case UserStatus.PRIVATE:
                abort(403)
            case UserStatus.PUBLIC:
                profile = profile_service.get_profile(db_session, user.id)
                return render_template("view_user_team.html", username=user.username, team=profile.team)
            case _:
                abort(404)

@bp.get("/profile")
@login_required
def get_user_profile():
    SessionLocal = current_app.extensions["session_factory"]
    profile_service = current_app.extensions["profile_service"]
    with SessionLocal() as db_session:
        profile = profile_service.get_profile(db_session, session["user_id"])

    if profile is None:
        logout_user()
        return redirect(url_for(".get_login"))

    return render_template("user_profile.html", profile=profile)

@bp.get("/login")
def get_login():
    return render_template("login.html")

@bp.get("/signup")
def get_signup():
    return render_template("signup.html")

@bp.post("/signout")
def post_logout():
    logger.info("logout user_id=%s source_ip=%s", session.get("user_id"), request.remote_addr)
    logout_user()
    return redirect(url_for(".landing_page"))

# Endpoint for submitting signup requests.
@bp.post("/signup")
@request_filter(SignupPayloadFilter, "form", error_template="signup.html", error_message="Invalid username, email or password entry.")
@rate_limiter("signup", "signup.html", "You are rate limited please try again later.")
def post_signup(payload: SignupPayloadFilter):

    client_ip = request.remote_addr or "unknown ip"
    SessionLocal = current_app.extensions["session_factory"]
    auth_service = current_app.extensions["auth_service"]

    with SessionLocal() as db_session:
        result = auth_service.register_user(
            db_session,
            payload.username,
            str(payload.email),
            payload.password,
        )

    match result.status:
        case RegisterStatus.CREATED:
            login_user(result.user_id)
            logger.info("signup_success user_id=%s source_ip=%s", result.user_id, client_ip)
            return redirect(url_for(".get_user_profile"))

        case RegisterStatus.DUPLICATE:
            return render_template(
                "signup.html",
                error="Registration could not be completed with those details. "
                      "If you already have an account, please log in.",
            )

        case RegisterStatus.DB_ERROR:
            return render_template("signup.html", error="An issue has occurred. Please try again."), 500


@bp.post("/team/edit")
@login_required
@request_filter(EditTeamPayloadFilter, "json", error_message="Invalid Pokemon Data")
def save_edit_team(payload: EditTeamPayloadFilter):
    user_id = session["user_id"]
    SessionLocal = current_app.extensions["session_factory"]
    edit_team_service = current_app.extensions["edit_team_service"]
    team = EditTeamInputDTO(
        slots=tuple(
            TeamSlotInputDTO(
                slot_number=slot.slot_number,
                pokemon_id=slot.pokemon_id,
                ability_id=slot.ability_id,
                nature_id=slot.nature_id,
                moves=slot.moves,
                stats=PokemonStatBlockDTO(
                    hp=slot.stats.hp,
                    attack=slot.stats.attack,
                    defense=slot.stats.defense,
                    special_attack=slot.stats.special_attack,
                    special_defense=slot.stats.special_defense,
                    speed=slot.stats.speed,
                ),
            )
            for slot in payload.slots
        )
    )
    with SessionLocal() as db_session:
        result = edit_team_service.save_user_team(db_session, user_id, team)
    match result.status:
        case SaveStatus.SAVED:
            logger.info("user_team_save_success user_id=%s", user_id)
            return redirect(url_for(".get_user_profile")), 302
        case SaveStatus.INVALID:
            logger.warning("user_team_save_invalid_failure user_id=%s", user_id)
            return {"error": "Team data is invalid"}, 400
        case SaveStatus.DB_ERROR:
            logger.warning("user_team_save_db_error user_id=%s", user_id)
            return {"error": "An error has occurred"}, 500


@bp.post("/login")
@request_filter(
    LoginPayloadFilter,
    "form",
    error_template="login.html",
    error_message="Invalid username or password format.",
)
@rate_limiter("login", "login.html", "Too many login attempts.")
def post_login(payload: LoginPayloadFilter):
    client_ip = request.remote_addr or "unknown ip"
    SessionLocal = current_app.extensions["session_factory"]
    auth_service = current_app.extensions["auth_service"]
    with SessionLocal() as db_session:
        result = auth_service.authenticate(
            db_session,
            payload.username,
            payload.password,
            ip_address=client_ip,
            timestamp=datetime.now(UTC).isoformat(),
        )

    match result.status:
        case AuthStatus.SUCCESS:
            login_user(result.user_id)
            logger.info("login_success user_id=%s source_ip=%s", result.user_id, client_ip)
            return redirect(url_for(".get_user_profile"))

        case AuthStatus.INVALID_CREDENTIALS:
            logger.warning("login_failure username=%s source_ip=%s", payload.username, client_ip)
            return render_template("login.html", error="Invalid username or password"), 401


@bp.after_request
def add_sec_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    response.headers.pop('Server', None)

    return response

# Listen on all interface's port 5000
if __name__ == "__main__":
    create_app().run(debug=False)
