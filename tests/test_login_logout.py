import re

import pytest
from sqlalchemy import create_engine, delete, func, select
from sqlalchemy.orm import sessionmaker

from src.pokemon_team_maker.app import create_app
from src.pokemon_team_maker.password_validator import hash_password
from src.pokemon_team_maker.models.login_attempt_model import LoginAttempt
from src.pokemon_team_maker.models.user_model import User

TEST_DB_URL = "sqlite:///database_testing.db"

"""
HTTP status codes used in login/logout tests:
    200 OK: request completed successfully.
    302 Found: redirect, usually to the profile page after a successful login.
    400 Bad Request: submitted login data was invalid or malformed.
    401 Unauthorized: login failed because the credentials did not match.
"""


def _create_existing_user(
    db,
    username: str = "testuser",
    email: str = "test@example.com",
    password: str = "SecurePassword123",
) -> int:
    user = User(
        username=username,
        email=email,
        password=hash_password(password),
        is_public=True,
    )
    db.add(user)
    db.flush()
    user_id = user.id
    db.commit()
    return user_id


def _csrf_token(client, path="/login"):
    response = client.get(path)
    match = re.search(
        r'name="csrf_token" value="([^"]+)"',
        response.get_data(as_text=True),
    )
    assert match is not None
    return match.group(1)


@pytest.fixture
def client():
    app = create_app(TEST_DB_URL)
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def csrf_client():
    app = create_app(TEST_DB_URL)
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def db():
    engine = create_engine(TEST_DB_URL)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture(autouse=True)
def clean_database(db):
    db.execute(delete(LoginAttempt))
    db.execute(delete(User))
    db.commit()


# Login endpoint rejects payloads that do not conform to the schema.
def test_CT_LOGI_00_2_01(client, db):
    response = client.post("/login", data={
        "username": "ab",
        "password": "123",
    })

    assert response.status_code == 400

    page = response.get_data(as_text=True)
    assert "Sign In" in page
    assert "Invalid username or password format." in page
    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 0


# Login endpoint rejects an empty payload.
def test_CT_LOGI_00_2_02(client, db):
    response = client.post("/login", data={})

    assert response.status_code == 400

    page = response.get_data(as_text=True)
    assert "Sign In" in page
    assert "Invalid username or password format." in page
    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 0


# System authenticates a session for an existing user and redirects to their profile page.
def test_CT_LOGI_02_1_01(client, db):
    username = "testuser"
    password = "SecurePassword123"
    user_id = _create_existing_user(db, username=username, password=password)

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })

    # A redirect to the profile page, not the login form.
    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"

    # The client has an authenticated session for the existing user.
    with client.session_transaction() as session:
        assert session.get("user_id") == user_id

    # The authenticated session grants access to the profile page.
    profile = client.get("/profile")
    assert profile.status_code == 200

    page = profile.get_data(as_text=True)
    assert f"Welcome, {username}" in page

    # The successful attempt is recorded for audit purposes.
    attempt = db.scalar(select(LoginAttempt).where(LoginAttempt.username == username))
    assert attempt is not None
    assert attempt.success is True


# Login usernames are normalised to lowercase before lookup.
def test_login_username_is_case_insensitive(client, db):
    username = "testuser"
    password = "SecurePassword123"
    _create_existing_user(db, username=username, password=password)

    response = client.post("/login", data={
        "username": "TESTUSER",
        "password": password,
    })

    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"


# System rejects login with a username that does not match an existing account.
def test_CT_LOGI_02_2_01(client, db):
    response = client.post("/login", data={
        "username": "missinguser",
        "password": "SecurePassword123",
    })

    assert response.status_code == 401

    page = response.get_data(as_text=True)
    assert "Sign In" in page
    assert "Invalid username or password" in page

    with client.session_transaction() as session:
        assert session.get("user_id") is None

    # The failed attempt is recorded for audit purposes.
    attempt = db.scalar(select(LoginAttempt).where(LoginAttempt.username == "missinguser"))
    assert attempt is not None
    assert attempt.success is False


# System rejects login with the correct username but an incorrect password.
def test_CT_LOGI_02_2_02(client, db):
    username = "testuser"
    _create_existing_user(db, username=username)

    response = client.post("/login", data={
        "username": username,
        "password": "IncorrectPassword123",
    })

    assert response.status_code == 401

    page = response.get_data(as_text=True)
    assert "Sign In" in page
    assert "Invalid username or password" in page

    with client.session_transaction() as session:
        assert session.get("user_id") is None

    # The failed attempt is recorded for audit purposes.
    attempt = db.scalar(select(LoginAttempt).where(LoginAttempt.username == username))
    assert attempt is not None
    assert attempt.success is False


# System terminates the authenticated session and redirects to the home page.
def test_CT_LOGO_03_1_01(client, db):
    username = "testuser"
    password = "SecurePassword123"
    _create_existing_user(db, username=username, password=password)

    login = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert login.status_code == 302

    response = client.post("/signout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as session:
        assert session.get("user_id") is None


# After logout profile page is no longer accessible.
def test_CT_LOGO_03_2_01(client, db):
    username = "testuser"
    password = "SecurePassword123"
    _create_existing_user(db, username=username, password=password)

    login = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert login.status_code == 302

    logout = client.post("/signout")
    assert logout.status_code == 302

    profile = client.get("/profile")

    assert profile.status_code == 302
    assert profile.headers["Location"] == "/login"


# A state-changing request with a valid CSRF token is accepted.
def test_CT_CSRF_00_4_01(csrf_client, db):
    username = "testuser"
    password = "SecurePassword123"
    _create_existing_user(db, username=username, password=password)

    token = _csrf_token(csrf_client)

    response = csrf_client.post("/login", data={
        "username": username,
        "password": password,
        "csrf_token": token,
    })

    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"


# A state-changing request with an invalid CSRF token is rejected.
def test_CT_CSRF_00_5_01(csrf_client, db):
    username = "testuser"
    password = "SecurePassword123"
    _create_existing_user(db, username=username, password=password)

    response = csrf_client.post("/login", data={
        "username": username,
        "password": password,
        "csrf_token": "invalid-token",
    })

    assert response.status_code == 400
    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 0

    with csrf_client.session_transaction() as session:
        assert session.get("user_id") is None
