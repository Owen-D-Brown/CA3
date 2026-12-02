from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.pokemon_model import Pokemon
from ..models.team_pokemon_model import TeamPokemon


class TeamPokemonRepository:
    def list_by_user_id(self, session: Session, user_id: int) -> list[tuple[TeamPokemon, Pokemon]]:
        stmt = (select(TeamPokemon, Pokemon)
                .join(Pokemon, TeamPokemon.pokemon_id == Pokemon.id)
                .where(TeamPokemon.user_id == user_id)
                .order_by(TeamPokemon.slot_number))
        return session.execute(stmt).all()
