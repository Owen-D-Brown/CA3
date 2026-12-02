import time

from sqlalchemy import select, func

from src.pokemon_team_maker.models.user_model import User
from src.pokemon_team_maker.password_validator import verify_password, hash_password

# Registration endpoint rejects payloads that do not conform to the schema.
def test_CT_REG_00_2_01(client):
    response = client.post("/signup", data={
        "username": "ab",
        "email": "invalid-email",
        "password": "123"
    })

    assert response.status_code == 400


# Registration endpoint rejects an empty payload.
def test_CT_REG_00_2_02(client, db):
    response = client.post("/signup", data={})

    assert response.status_code == 400
    assert db.scalar(select(func.count()).select_from(User)) == 0


# System creates an account for a new user and redirects to their profile page.
def test_CT_REG_01_1_01(client, db):
    username = "testuser"
    email = "test@example.com"
    password = "SecurePassword123"

    response = client.post("/signup", data={
        "username": username,
        "email": email,
        "password": password,
    })

    # A redirect to the profile page, not the form.
    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"

    # Exactly one account exists and it holds the submitted details.
    user = db.scalar(select(User).where(User.username == username))
    assert user is not None
    assert user.email == email
    assert db.scalar(select(func.count()).select_from(User)) == 1

    # The stored value is a non-plaintext Argon2id hash of the submitted password.
    assert user.password != password
    assert user.password.startswith("$argon2id$")
    assert verify_password(user.password, password)

    # The client has an authenticated session.
    with client.session_transaction() as session:
        assert session.get("user_id") == user.id

    assert response.status_code == 302


# System rejects registration using an existing email address and returns the signup form with a neutral error message.
def test_CT_REG_01_3_01(client, db, make_user):
    existing_username = "existinguser"
    existing_email = "taken@example.com"
    new_username = "newuser"
    make_user(username=existing_username,
              email=existing_email,
              password="ExistingPassword123",
              is_public=True)

    response = client.post("/signup", data={
        "username": new_username,
        "email": existing_email,
        "password": "SecurePassword123",
    })

    assert response.status_code == 200

    assert response.request.path == "/signup"
    assert db.scalar(select(User).where(User.username == new_username)) is None
    with client.session_transaction() as session:
        assert session.get("user_id") is None


# System rejects registration using an existing username and returns the signup form with a neutral error message.
def test_CT_REG_01_4_01(client, db, make_user):
    existing_username = "existinguser"
    existing_email = "taken@example.com"
    new_email = "new@example.com"

    make_user(
        username=existing_username,
        email=existing_email,
        password=hash_password("ExistingPassword123"),
        is_public=True,
    )

    response = client.post("/signup", data={
        "username": existing_username,
        "email": new_email,
        "password": "SecurePassword123",
    })

    assert response.status_code == 200

    assert response.request.path == "/signup"
    assert db.scalar(select(User).where(User.email == new_email)) is None

    with client.session_transaction() as session:
        assert session.get("user_id") is None


# System permits the first five schema-valid registration attempts within the rolling window.
def test_CT_REG_01_5_01(client, db, rate_payload):
    for n in range(1, 6):
        response = client.post("/signup", data=rate_payload(n, "signup"))
        assert response.status_code == 302, f"attempt {n} was rate limited"

    # All five attempts were distinct, so all five accounts exist.
    assert db.scalar(select(func.count()).select_from(User).where(User.username.like("rateuser%"))) == 5


# System rejects the sixth schema-valid registration attempt within the rolling window.
def test_CT_REG_01_5_02(client, db, rate_payload):
    for n in range(1, 6):
        response = client.post("/signup", data=rate_payload(n, "signup"))
        assert response.status_code == 302

    response = client.post("/signup", data=rate_payload(6, "signup"))

    assert response.status_code == 429
    assert db.scalar(select(User).where(User.username == "rateuser6")) is None


# System permits further registration attempts once the rolling window allows them.
def test_CT_REG_01_5_03(client, db, rate_payload):
    for n in range(1, 6):
        response = client.post("/signup", data=rate_payload(n, "signup"))
        assert response.status_code == 302

    blocked = client.post("/signup", data=rate_payload(6, "signup"))
    assert blocked.status_code == 429

    # Let the two-second test window expire.
    time.sleep(6)

    response = client.post("/signup", data=rate_payload(7, "signup"))

    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"


# A payload rejected by schema validation does not count towards the rate limit.
def test_CT_REG_01_5_04(client, db, rate_payload):
    for _ in range(6):
        response = client.post("/signup", data={
            "username": "ab",
            "email": "invalid-email",
            "password": "123",
        })
        assert response.status_code == 400

    # Six schema-invalid attempts exceed the limit of five, so this only succeeds
    # if none of them were counted.
    response = client.post("/signup", data=rate_payload(1, "signup"))

    assert response.status_code == 302
    assert response.headers["Location"] == "/profile"


# The rate limit is enforced per source IP address.
def test_CT_REG_01_5_05(client, db, rate_payload):
    for n in range(1, 6):
        response = client.post("/signup", data=rate_payload(n, "signup"),
                               environ_base={"REMOTE_ADDR": "10.0.0.1"})
        assert response.status_code == 302

    sixth = client.post("/signup", data=rate_payload(6, "signup"),
                        environ_base={"REMOTE_ADDR": "10.0.0.1"})
    assert sixth.status_code == 429
    assert db.scalar(select(User).where(User.username == "rateuser6")) is None

    # A different source IP address starts with its own budget.
    other = client.post("/signup", data=rate_payload(7, "signup"),
                        environ_base={"REMOTE_ADDR": "10.0.0.2"})

    assert other.status_code == 302
    assert other.headers["Location"] == "/profile"

# Systme rejects common password
def test_CT_REG_01_8_01(client, db):
    username = "testuser"
    email = "test@example.com"
    password = "demon1q2w3e4r5t"

    response = client.post("/signup", data={
        "username": username,
        "email": email,
        "password": password,
    })
    assert response.status_code == 400
    assert db.scalar(select(func.count()).select_from(User)) == 0
