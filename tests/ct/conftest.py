import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from src.pokemon_team_maker.app import create_app
from src.pokemon_team_maker.models.login_attempt_model import LoginAttempt
from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon
from src.pokemon_team_maker.models.user_model import User
from src.pokemon_team_maker.password_validator import hash_password

# Note: We aren't testing the production rolling window time allowance here for the sake of speed. Functionality should remain the same.
@pytest.fixture
def client(test_db_url):
    app = create_app(test_db_url, signup_window_seconds=5.0, login_window_seconds=5.0)
    # Turn CSRF protection off for most CT tests - This is an individually testable requirement.
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as test_client:
        yield test_client

@pytest.fixture
def db(test_db_url):
    engine = create_engine(test_db_url)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture(autouse=True)
def clean_database(db):
    db.execute(delete(TeamPokemon))
    db.execute(delete(LoginAttempt))
    db.execute(delete(User))
    db.commit()

@pytest.fixture
def make_user(db):
    def _make(username: str = "testuser", email: str = "test@example.com", password: str = "SecurePassword123", is_public: bool = True) -> int:
        user = User(
            username = username,
            email = email,
            password = hash_password(password),
            is_public = is_public
        )
        db.add(user)
        db.flush()
        user_id = user.id
        db.commit()
        return user_id
    return _make

@pytest.fixture()
def rate_payload():
    def _rate_payload(n: int, type: str) -> dict[str, str]:
        if type == "signup":
            return {
                "username": f"rateuser{n}",
                "email": f"rate{n}@example.com",
                "password": "SecurePassword123",
            }
        elif type == "login":
            return {
                "username": f"rateuser{n}",
                "password": "SecurePassword123",
            }
    return _rate_payload