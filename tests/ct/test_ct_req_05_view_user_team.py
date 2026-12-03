from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon


def add_team_member(db, user_id: int, pokemon_id: int = 1, slot_number: int = 1) -> None:
    db.add(TeamPokemon(
        user_id=user_id,
        slot_number=slot_number,
        pokemon_id=pokemon_id,
        ability_id=10,
        nature_id=1,
        move_1_id=4,
    ))
    db.commit()


# Visitor is not allowed to view a private user's team.
def test_ct_vew_05_1_01(client, db, make_user):
    user_id = make_user(username="privateuser", is_public=False)
    add_team_member(db, user_id)

    response = client.get("/view/privateuser")

    assert response.status_code == 403
    assert b"bulbasaur" not in response.data


# Visitor is not allowed to view a non-existent user's team.
def test_ct_vew_05_1_02(client):
    response = client.get("/view/nobody")

    assert response.status_code == 403


# Visitor is allowed to view a public user's team.
def test_ct_vew_05_2_01(client, db, make_user):
    user_id = make_user(username="publicuser", is_public=True)
    add_team_member(db, user_id, pokemon_id=1, slot_number=1)
    add_team_member(db, user_id, pokemon_id=2, slot_number=2)

    response = client.get("/view/publicuser")

    assert response.status_code == 200
    body = response.data.decode()
    assert "publicuser" in body
    assert "Slot 1:" in body
    assert "bulbasaur (#1)" in body
    assert "Slot 2:" in body
    assert "ivysaur (#2)" in body
