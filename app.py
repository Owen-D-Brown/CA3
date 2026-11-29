import time
from datetime import UTC, datetime

from flask import Flask, session, request, render_template, redirect, url_for
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from decorators import request_filter, LoginPayloadFilter, SignupPayloadFilter
from app_logging import AppLogger
from password_validator import verify_password, hash_password
from rate_limiter import RateLimiter
from repositories.login_attempts_repository import LoginRepository, LoginAttempt
from repositories.users_repository import UsersRepository, User

app = Flask(__name__)
logger = AppLogger("pokemon_team_maker")
# key here
app.secret_key = "replace-in-prod"

engine = create_engine("sqlite:///database.db")
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
user_dao = UsersRepository()
login_dao = LoginRepository()

login_rate_limit = RateLimiter(max_attempts=5, window_seconds=60.0)
signup_rate_limit = RateLimiter(max_attempts=5, window_seconds=300.0)

# Compared against when the username does not exist, so that a failed login
# performs the same Argon2 work whether or not the account exists.
DUMMY_PASSWORD_HASH = hash_password("dummy-password-for-timing-comparison")


def create_app(
    database_url: str = "sqlite:///database.db",
    signup_attempts: int = 5,
    signup_window_seconds: float = 300.0,
    login_attempts: int = 5,
    login_window_seconds: float = 60.0,
) -> Flask:

    global engine, SessionLocal, signup_rate_limit, login_rate_limit
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    signup_rate_limit = RateLimiter(signup_attempts, signup_window_seconds)
    login_rate_limit = RateLimiter(login_attempts, login_window_seconds)
    return app


@app.get("/")
def landing_page():
    return render_template("landing.html")

@app.get("/profile")
def get_user_profile():
    user_id = session.get("user_id")
    if user_id is None:
        session.clear()
        return redirect(url_for("get_login"))

    with SessionLocal() as db_session:
        user = user_dao.get_by_id(db_session, user_id)
        if user is None:
            session.clear()
            return redirect(url_for("get_login"))
        return render_template("user_profile.html", user=user)

@app.get("/login")
def get_login():
    return render_template("login.html")

@app.get("/signup")
def get_signup():
    return render_template("signup.html")

@app.get("/signout")
def get_logout():
    logger.info("logout user_id=%s source_ip=%s", session.get("user_id"), request.remote_addr)
    session.clear()
    return redirect(url_for("landing_page"))

# Endpoint for submitting signup requests.
@app.post("/signup")
@request_filter(SignupPayloadFilter, "form", error_template="signup.html", error_message="Invalid username, email or password format.")
def post_signup(payload: SignupPayloadFilter):

    # Determine if the connecting IP has exceeded the > 5 requests in a 300-second window rate limit.
    client_ip = request.remote_addr or "unknown ip"
    now = time.monotonic()
    if signup_rate_limit.allow(client_ip, now):
        try:
            with SessionLocal() as db_session:

                # Determine that the username and email are not already in use, create the user and session, redirect to profile page.
                if user_dao.get_by_username(db_session, payload.username) is None and user_dao.get_by_email(db_session, payload.email) is None:
                    password = hash_password(payload.password)
                    new_user = User(email=str(payload.email), username=payload.username, password=password, is_public=True)
                    user_dao.create_user(db_session, new_user)
                    db_session.commit()
                    session.clear()
                    session["user_id"] = new_user.id
                    logger.info("signup_success user_id=%s source_ip=%s", new_user.id, client_ip)
                    return redirect(url_for("get_user_profile"))

                else:
                    return render_template(
                        "signup.html",
                        error="Registration could not be completed with those details. "
                              "If you already have an account, please log in.",
                    )

        # Database UNIQUE error - Would rarely be thrown except for race conditions.
        except IntegrityError:
            return render_template("signup.html", error="An issue has occurred. Please try again."), 500

    else:
        return render_template("signup.html", error="You are rate limited please try again later."), 429



@app.post("/login")
@request_filter(
    LoginPayloadFilter,
    "form",
    error_template="login.html",
    error_message="Invalid username or password format.",
)
def post_login(payload: LoginPayloadFilter):
    rate_limit_now = time.monotonic()
    attempt_timestamp = datetime.now(UTC).isoformat()
    client_ip = request.remote_addr or "unknown ip"
    if login_rate_limit.allow(client_ip, rate_limit_now):
        with SessionLocal() as db_session:
            user = user_dao.get_by_username(db_session, payload.username)
            login_attempt = LoginAttempt(
                ip_address=client_ip,
                username=payload.username,
                success=False,
                timestamp=attempt_timestamp,
            )
            stored_hash = user.password if user is not None else DUMMY_PASSWORD_HASH
            password_ok = verify_password(stored_hash, payload.password)

            if user is None or not password_ok:
                login_dao.write_attempt(session = db_session, attempt=login_attempt)
                db_session.commit()
                logger.warning("login_failure username=%s source_ip=%s", payload.username, client_ip)
                return render_template("login.html", error="Invalid username or password"), 401
                # return
            else:
                # valid login
                login_attempt.success=True
                login_dao.write_attempt(session = db_session, attempt=login_attempt)
            db_session.commit()
            session.clear()
            session["user_id"] = user.id
            logger.info("login_success user_id=%s source_ip=%s", user.id, client_ip)
            return redirect(url_for("get_user_profile"))
            # call view
            # return profile page
    else:
        logger.warning("login_rate_limited username=%s source_ip=%s", payload.username, client_ip)
        return render_template("login.html", error="Too many login attempts."), 429

if __name__ == "__main__":
    app.run(debug=True)
