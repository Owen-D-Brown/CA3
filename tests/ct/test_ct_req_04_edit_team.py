from sqlalchemy import select

from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon


BASE_STATS = {
    "hp": 0,
    "attack": 0,
    "defense": 0,
    "special_attack": 0,
    "special_defense": 0,
    "speed": 0,
}


def login_as(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id

def slot(pokemon_id: int=1, slot_number: int=1, ability_id=10, nature_id: int=1, moves: tuple[int,...]=(4,), stats: dict[str,int] | None = None, ):
    return {
        "slot_number": slot_number,
        "pokemon_id": pokemon_id,
        "ability_id": ability_id,
        "nature_id": nature_id,
        "moves": list(moves),
        "stats": stats if stats is not None else stat_block(),
    }

def stat_block(hp: int=0, attack: int=0, defense: int=0, special_attack: int=0, special_defense: int=0, speed: int=0, ):
    return {
        "hp": hp,
        "attack": attack,
        "defense": defense,
        "special_attack": special_attack,
        "special_defense": special_defense,
        "speed": speed,
    }

def payload(slots):
    return {"slots": slots}


def team_rows(db, user_id):
    db.expire_all()
    return list(
        db.scalars(
            select(TeamPokemon).where(TeamPokemon.user_id == user_id)
        )
    )

# System doesnt let more than six pokemon be saved.
def test_CT_EDT_04_1_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    response = client.post("/team/edit", json=payload((
        slot(1, 1, ability_id=10, moves=(4,)),
        slot(2, 2, ability_id=10, moves=(4,)),
        slot(3, 3, ability_id=10, moves=(4,)),
        slot(4, 4, ability_id=9, moves=(5,)),
        slot(5, 5, ability_id=9, moves=(5,)),
        slot(6, 6, ability_id=9, moves=(5,)),
        slot(7, 7, ability_id=71, moves=(16,)),
    )))

    assert response.status_code == 400
    assert team_rows(db, user_id) == []

# System does not allow duplicate pokemon
def test_CT_EDT_04_1_02(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    response = client.post("/team/edit", json=payload((
        slot(1, 1),
        slot(1, 2),
    )))

    assert response.status_code == 400
    assert team_rows(db, user_id) == []

# System rejects illegal ability
def test_CT_EDT_04_2_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    # Ability 1 exists, but is not in bulbasaur's pokemon_abilities set.
    response = client.post("/team/edit", json=payload((
        slot(1, 1, ability_id=1),
    )))

    assert response.status_code == 400
    assert team_rows(db, user_id) == []

# System rejects illegal nature
def test_CT_EDT_04_3_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    response = client.post("/team/edit", json=payload((
        slot(1, 1, nature_id=999),
    )))

    assert response.status_code == 400
    assert team_rows(db, user_id) == []

# System rejects more than 4 moves
def test_CT_EDT_04_4_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    # Five legal moves
    response = client.post("/team/edit", json=payload((
        slot(1, 1, moves=(4, 14, 23, 38, 39)),
    )))
    assert response.status_code == 400
    assert team_rows(db, user_id) == []

    # Move 1 exists, but is not in bulbasaur's pokemon_moves
    response = client.post("/team/edit", json=payload((
        slot(1, 1, moves=(1,)),
    )))
    assert response.status_code == 400
    assert team_rows(db, user_id) == []



# System rejects more than 32 in one stat, and 66 across all
# Maybe make this two tests
def test_CT_EDT_04_5_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    response = client.post("/team/edit", json=payload([
        slot(1, 1, stats=stat_block(hp=33)),
    ]))
    assert response.status_code == 400
    assert team_rows(db, user_id) == []

    response = client.post("/team/edit", json=payload([
        slot(1, 1, stats=stat_block(hp=32, attack=32, defense=3)),
    ]))
    assert response.status_code == 400
    assert team_rows(db, user_id) == []

# The system allows saving a valid pokemon
def test_CT_EDT_04_6_01(client, db, make_user):
    user_id = make_user()
    login_as(client, user_id)

    first = client.post("/team/edit", json=payload((
        slot(1, 1),
    )))
    assert first.status_code == 302
    assert first.headers["Location"] == "/profile"

    second = client.post("/team/edit", json=payload((
        slot(2, 2),  # ivysaur, ability 10 and move 4 are also legal
    )))
    assert second.status_code == 302
    assert second.headers["Location"] == "/profile"

    rows = team_rows(db, user_id)
    assert len(rows) == 1
    assert rows[0].pokemon_id == 2
    assert rows[0].slot_number == 2

# Unauthenticated users cannot access the page
def test_CT_EDT_04_7_01(client):
    response = client.get("/team/edit")
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"

    response = client.post("/team/edit", json={"slots": []})
    assert response.status_code == 302
    assert response.headers["Location"] == "/login"