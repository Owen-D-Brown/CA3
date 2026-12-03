"""
SELECT a.id, a.name, a.description
FROM pokemon_abilities AS pa
JOIN abilities AS a ON pa.ability_id = a.id
WHERE pa.pokemon_id = ?;

SELECT m.id, m.name, m.type, m.power, m.stat_type, m.description
FROM pokemon_moves AS pm
JOIN moves AS m ON pm.move_id = m.id
WHERE pm.pokemon_id = ?;
"""
from collections import defaultdict

from sqlalchemy import select, delete, text
from sqlalchemy.orm import Session

from src.pokemon_team_maker.models.ability_model import Ability
from src.pokemon_team_maker.models.dto.edit_team_dtos import PokemonDTO
from src.pokemon_team_maker.models.move_model import Move
from src.pokemon_team_maker.models.nature_model import Nature
from src.pokemon_team_maker.models.pokemon_ability_model import PokemonAbility
from src.pokemon_team_maker.models.pokemon_model import Pokemon
from src.pokemon_team_maker.models.pokemon_move_model import PokemonMove
from src.pokemon_team_maker.models.team_pokemon_model import TeamPokemon


class EditTeamRepository:

    def get_team_rows(self, session: Session, user_id: int) -> list[tuple[TeamPokemon, Pokemon]]:
        stmt = (
            select(TeamPokemon, Pokemon)
            .join(Pokemon, TeamPokemon.pokemon_id == Pokemon.id)
            .where(TeamPokemon.user_id == user_id)
            .order_by(TeamPokemon.slot_number)
        )
        return session.execute(stmt).all()

    def get_all_pokemon(self, session: Session):
        return list(session.scalars(select(Pokemon).order_by(Pokemon.pokedex_number)))

    def get_pokemon_by_id(self, session: Session, pokemon_id: int):
        return session.get(Pokemon, pokemon_id)

    def get_natures(self, session: Session):
        return list(session.scalars(select(Nature).order_by(Nature.name)))

    # Better than doing 1 at a time in the service
    def get_abilities_for_pokemon_ids(self, session: Session, pokemon_ids: set[int]) -> dict[int, list[Ability]]:
        if not pokemon_ids:
            return {}

        stmt = (
            select(PokemonAbility.pokemon_id, Ability)
            .join(Ability, PokemonAbility.ability_id == Ability.id)
            .where(PokemonAbility.pokemon_id.in_(pokemon_ids))
            .order_by(Ability.name)
        )
        abilities = defaultdict(list)

        for pokemon_id, ability in session.execute(stmt):
            abilities[pokemon_id].append(ability)

        return dict(abilities)

    def get_moves_for_pokemon_ids(self, session: Session, pokemon_ids: set[int]) -> dict[int, list[Move]]:
        stmt = (
            select(PokemonMove.pokemon_id, Move)
            .join(Move, PokemonMove.move_id == Move.id)
            .where(PokemonMove.pokemon_id.in_(pokemon_ids))
            .order_by(Move.name)
        )
        moves = defaultdict(list[Move])
        for pokemon_id, move in session.execute(stmt):
            moves[pokemon_id].append(move)
        return moves

    def get_legal_pokemon_ability_ids(self, session: Session, pokemon_id: int) -> set[int]:
        stmt = select(PokemonAbility.ability_id).where(
            PokemonAbility.pokemon_id == pokemon_id
        )
        return set(session.scalars(stmt))

    def get_legal_pokemon_move_ids(self, session: Session, pokemon_id: int) -> set[int]:
        stmt = select(PokemonMove.move_id).where(
            PokemonMove.pokemon_id == pokemon_id
        )
        return set(session.scalars(stmt))

    def get_multiple_pokemon(self, session: Session, pokemon_ids: set[int]) -> dict[int, Pokemon]:
        if not pokemon_ids:
            return {}
        stmt = select(Pokemon).where(Pokemon.id.in_(pokemon_ids))
        return {pokemon.id: pokemon for pokemon in session.scalars(stmt)}


    def replace_all_members_for_user(self, session: Session, user_id: int, rows: list[TeamPokemon]) -> None:
        session.execute(delete(TeamPokemon).where(TeamPokemon.user_id == user_id))
        session.add_all(rows)
        session.flush()

    # Python isn't type checked, so pokemon_id: int isn't enforced.
    def get_pokemon_by_id_unsafe(self, session: Session, pokemon_id: int) -> Pokemon | None:
        row = session.execute(
            text(f"SELECT * FROM pokemon WHERE id = {pokemon_id}")
        ).mappings().first()

        if row is None:
            return None

        return Pokemon(
            id=row["id"],
            name=row["name"],
            pokedex_number=row["pokedex_number"],
            sprite_path=row["sprite_path"],
            type_1=row["type_1"],
            type_2=row["type_2"],
            hp=row["hp"],
            attack=row["attack"],
            defense=row["defense"],
            special_attack=row["special_attack"],
            special_defense=row["special_defense"],
            speed=row["speed"],
        )