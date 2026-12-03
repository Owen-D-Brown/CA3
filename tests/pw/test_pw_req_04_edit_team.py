import pytest
from playwright.sync_api import expect
from sqlalchemy import delete, select

from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon
from src.pokemon_team_maker.models.user_model import User


@pytest.fixture
def clear_user_team(pw_app, seeded_user):
    SessionLocal = pw_app.extensions["session_factory"]

    def clear():
        with pw_app.app_context():
            with SessionLocal() as db:
                user = db.scalar(select(User).where(User.username == seeded_user["username"]))
                db.execute(delete(TeamPokemon).where(TeamPokemon.user_id == user.id))
                db.commit()

    clear()
    yield seeded_user
    clear()


def login(page, pw_server, user):
    page.goto(f"{pw_server}/login")
    page.get_by_label("Username").fill(user["username"])
    page.get_by_label("Password").fill("ExistingPassword123")
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url(f"{pw_server}/profile")



def choose_pokemon(page, slot, pokemon_id, move_id):
    card = page.locator(".team-card").nth(slot - 1)

    # Listen to responses from the server after changing pokemon option
    with page.expect_response(lambda response: response.url.endswith(f"/team/edit/pokemon/{pokemon_id}")):
        card.locator(".pokemon").select_option(pokemon_id)
    card.locator(".move").first.select_option(move_id)

    return card


def test_PW_EDT_UC4_SUCCESS_01(page, pw_server, clear_user_team):
    login(page, pw_server, clear_user_team)
    page.get_by_role("button", name="Edit Team").click()
    expect(page).to_have_url(f"{pw_server}/team/edit?")

    # Slot 1, bulbasaur, move 4 (acid-spray).
    choose_pokemon(page, slot=1, pokemon_id="1", move_id="4")

    page.get_by_role("button", name="Save team").click()

    expect(page).to_have_url(f"{pw_server}/profile")
    expect(page.get_by_text("Slot 1:", exact=True)).to_be_visible()
    expect(page.get_by_text("bulbasaur (#1)", exact=True)).to_be_visible()


def test_PW_EDT_UC4_7E_01(page, pw_server, clear_user_team):
    login(page, pw_server, clear_user_team)
    page.get_by_role("button", name="Edit Team").click()
    expect(page).to_have_url(f"{pw_server}/team/edit?")
    # Duplicate Pokemon in slots 1 and 2 => filter rejects with 400.
    choose_pokemon(page, slot=1, pokemon_id="1", move_id="4")
    choose_pokemon(page, slot=2, pokemon_id="1", move_id="4")

    with page.expect_response(
            lambda response: response.request.method == "POST"
                             and response.url.endswith("/team/edit")
    ) as response_info:
        page.get_by_role("button", name="Save team").click()

    assert response_info.value.status == 400
    expect(page).to_have_url(f"{pw_server}/team/edit?")
    expect(page.locator(".save-error")).to_have_text("Invalid Pokemon Data")

def test_PW_EDT_04_UC4_7A_01(page, pw_server, clear_user_team):
    login(page, pw_server, clear_user_team)

    page.get_by_role("button", name="Edit Team").click()
    expect(page).to_have_url(f"{pw_server}/team/edit?")

    choose_pokemon(page, slot=1, pokemon_id="1", move_id="4")

    page.get_by_role("button", name="Cancel").click()

    expect(page).to_have_url(f"{pw_server}/profile")
    expect(page.get_by_text("No Pokemon selected.")).to_be_visible()