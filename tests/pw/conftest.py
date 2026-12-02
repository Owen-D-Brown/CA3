import threading

import pytest
from werkzeug.serving import make_server

from src.pokemon_team_maker.app import create_app
from src.pokemon_team_maker.models.user_model import User
from src.pokemon_team_maker.password_validator import hash_password


@pytest.fixture(scope="session")
def pw_app(test_database):
    return create_app(f"sqlite:///{test_database}", signup_window_seconds=30)

# We need a server to actually serve the app up on.
@pytest.fixture(scope="session")
def live_server(pw_app):
    # app.run blocks the process, make_server returns the server with the app as an object
    server = make_server("127.0.0.1", 0, pw_app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join(timeout=5)

# Doing this manually instead of with make_user for easier seperation of concerns.
@pytest.fixture(scope="session")
def seeded_user(pw_app):
    username = f"existing_reg_user"
    email = f"{username}@example.com"
    with pw_app.app_context():
        SessionLocal = pw_app.extensions["session_factory"]
        with SessionLocal() as db:
            db.add(User(
                username=username,
                email=email,
                password=hash_password("ExistingPassword123"),
                is_public=True,
            ))
            db.commit()
    return {"username": username, "email": email}

# Clears both rate limiters every test so attempts from one test don't leak into the next.
@pytest.fixture
def pw_server(pw_app, live_server):
    limiters = pw_app.extensions["rate_limiters"]
    for limiter in limiters.values():
        limiter._windows.clear()
    yield live_server
    for limiter in limiters.values():
        limiter._windows.clear()
