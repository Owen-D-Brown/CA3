import pytest
from playwright.sync_api import expect
from sqlalchemy import delete, select

from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon
from src.pokemon_team_maker.models.user_model import User
from src.pokemon_team_maker.password_validator import hash_password


@pytest.fixture
def view_users(pw_app):
    public = {"username": "pw_view_public", "email": "pw_view_public@example.com"}
    private = {"username": "pw_view_private", "email": "pw_view_private@example.com"}
    usernames = (public["username"], private["username"])

    def remove_users(db):
        ids = select(User.id).where(User.username.in_(usernames))
        db.execute(delete(TeamPokemon).where(TeamPokemon.user_id.in_(ids)))
        db.execute(delete(User).where(User.username.in_(usernames)))
        db.commit()

    with pw_app.app_context():
        SessionLocal = pw_app.extensions["session_factory"]
        with SessionLocal() as db:
            remove_users(db)
            public_user = User(
                username=public["username"],
                email=public["email"],
                password=hash_password("SecurePassword123"),
                is_public=True,
            )
            private_user = User(
                username=private["username"],
                email=private["email"],
                password=hash_password("SecurePassword123"),
                is_public=False,
            )
            db.add_all([public_user, private_user])
            db.flush()

            db.add_all([
                TeamPokemon(
                    user_id=public_user.id,
                    slot_number=1,
                    pokemon_id=1,
                    ability_id=10,
                    nature_id=1,
                    move_1_id=4,
                ),
                TeamPokemon(
                    user_id=public_user.id,
                    slot_number=2,
                    pokemon_id=2,
                    ability_id=10,
                    nature_id=1,
                    move_1_id=4,
                ),
                TeamPokemon(
                    user_id=private_user.id,
                    slot_number=1,
                    pokemon_id=2,
                    ability_id=10,
                    nature_id=1,
                    move_1_id=4,
                ),
            ])
            db.commit()

    yield {"public": public, "private": private}

    with pw_app.app_context():
        SessionLocal = pw_app.extensions["session_factory"]
        with SessionLocal() as db:
            remove_users(db)


def test_pw_vew_uc5_success_01(page, pw_server, view_users):
    username = view_users["public"]["username"]

    response = page.goto(f"{pw_server}/view/{username}")

    assert response.status == 200
    expect(page.get_by_role("heading", name=username)).to_be_visible()
    expect(page.get_by_text("Slot 1:", exact=True)).to_be_visible()
    expect(page.get_by_text("bulbasaur (#1)", exact=True)).to_be_visible()
    expect(page.get_by_text("Slot 2:", exact=True)).to_be_visible()
    expect(page.get_by_text("ivysaur (#2)", exact=True)).to_be_visible()


def test_pw_vew_uc5_2e1_01(page, pw_server, view_users):
    username = view_users["private"]["username"]

    response = page.goto(f"{pw_server}/view/{username}")

    assert response.status == 403
    expect(page.get_by_text("ivysaur (#2)")).to_have_count(0)


def test_pw_vew_uc5_2e2_01(page, pw_server, view_users):
    private_response = page.goto(f"{pw_server}/view/{view_users['private']['username']}")
    private_body = private_response.text()

    missing_response = page.goto(f"{pw_server}/view/pw_view_nobody")

    assert missing_response.status == 403
    assert missing_response.status == private_response.status
    assert missing_response.text() == private_body
