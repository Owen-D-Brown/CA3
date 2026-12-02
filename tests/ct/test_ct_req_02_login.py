import time

from sqlalchemy import select, func

from src.pokemon_team_maker.models.login_attempt_model import LoginAttempt
from src.pokemon_team_maker.models.user_model import User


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
def test_CT_LOGI_02_1_01(client, db, make_user):
    username = "testuser"
    password = "SecurePassword123"
    user_id = make_user(username=username, password=password)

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
def test_CT_LOGI_02_2_02(client, db, make_user):
    username = "testuser"
    make_user(username=username)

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



# System rejects the sixth schema-valid registration attempt within the rolling window.
def test_CT_LOGI_02_4_01(client, db, make_user):
    username = "rateuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    for n in range(1, 6):
        response = client.post("/login", data={
            "username": username,
            "password": password,
        })
        assert response.status_code == 302

    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 5


def test_CT_LOGI_02_4_02(client, db, make_user):
    username = "rateuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    for n in range(1, 6):
        response = client.post("/login", data={
            "username": username,
            "password": password,
        })
        assert response.status_code == 302

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert response.status_code == 429

    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 5

def test_CT_LOGI_02_4_03(client, db, make_user):
    username = "rateuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    for _ in range(5):
        response = client.post("/login", data={
            "username": username,
            "password": password,
        })
        assert response.status_code == 302

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert response.status_code == 429

    time.sleep(6)

    response = client.post("/login", data={
        "username": username,
        "password": password,
    })
    assert response.status_code == 302

# A payload rejected by schema validation does not count towards the rate limit.
def test_CT_LOGI_02_4_04(client, db, make_user):
    make_user(
        username="logiratetest",
        password="SecurePassword123",
        email="test@example.com"
    )
    for _ in range(6):
        response = client.post("/login", data={

        })
        assert response.status_code == 400

    # Six schema-invalid attempts exceed the limit of five, so this only succeeds
    # if none of them were counted.
    response = client.post("/login", data={
        "username":"logiratetest",
        "password":"SecurePassword123",
     })

    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"


# The rate limit is enforced per source IP address.
def test_CT_LOGI_02_4_05(client, db, make_user):
    username = "rateuser"
    password = "SecurePassword123"
    make_user(username=username, password=password)

    for _ in range(5):
        response = client.post("/login", data={
            "username": username,
            "password": password,
        }, environ_base={"REMOTE_ADDR": "10.0.0.1"})
        assert response.status_code == 302

    sixth = client.post("/login", data={
        "username": username,
        "password": password,
    }, environ_base={"REMOTE_ADDR": "10.0.0.1"})
    assert sixth.status_code == 429

    other = client.post("/login", data={
        "username": username,
        "password": password,
    }, environ_base={"REMOTE_ADDR": "10.0.0.2"})
    assert other.status_code == 302

    assert db.scalar(select(func.count()).select_from(LoginAttempt)) == 6