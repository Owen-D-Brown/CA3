from dataclasses import dataclass
from enum import Enum, auto
from operator import add

from sqlalchemy.orm import Session

from src.pokemon_team_maker.models.ability_model import Ability
from src.pokemon_team_maker.models.dto.edit_team_dtos import EditTeamDTO, TeamSlotDTO, PokemonStatBlockDTO, PokemonDTO, PokemonMoveDTO, PokemonAbilityDTO, PokemonNatureDTO, PokemonOptionsDTO
from src.pokemon_team_maker.models.move_model import Move
from src.pokemon_team_maker.models.pokemon_model import Pokemon
from src.pokemon_team_maker.repositories.edit_team_repository import EditTeamRepository


@dataclass(frozen=True)
class SaveStatus(Enum):
    SAVED = auto()
    INVALID = auto()
    DB_ERROR = auto()

@dataclass(frozen=True)
class SaveResult:
    status: SaveStatus

class EditTeamService:
    def __init__(self, dao: EditTeamRepository):
        self.dao = dao

    def get_edit_team(self, session: Session, user_id: int) -> EditTeamDTO:
        rows = self.dao.get_team_rows(session, user_id)
        by_slots = {}
        pokemon_ids = set()
        slots = []

        # Isolate the IDs for ease, determine which of the 6 slots have a pokemon
        for row, mon in rows:
            by_slots[row.slot_number] = (row, mon)
            pokemon_ids.add(mon.id)

        abilities = self.dao.get_abilities_for_pokemon_ids(session, pokemon_ids)
        moves = self.dao.get_moves_for_pokemon_ids(session, pokemon_ids)

    # Fill in any empty slots for the front end
        # Turns, say, 3 DB results into 6 TeamSlots,
        for slot_number in range(1, 7):
            if slot_number not in by_slots:
                slots.append(TeamSlotDTO(
                    pokemon=None,
                    slot_number=slot_number,
                    ability_id=None,
                    move_1_id=None,
                    move_2_id=None,
                    move_3_id=None,
                    move_4_id=None,
                    nature_id=None,
                    stat_adjustments=PokemonStatBlockDTO(0, 0, 0, 0, 0, 0),
                ))
                continue

            # Unpack the team pokemon row and the pokemon
            row, mon = by_slots[slot_number]

            # For slots present in by_slots, create a TeamSlotDTO
            # Have a protected helper function here to make packing up the ORM data
            # Into a DTO isn't as messy
            slots.append(TeamSlotDTO(
                pokemon=self._generate_pokemon_dto(
                    mon,
                    abilities.get(mon.id, []),
                    moves.get(mon.id, [])
                ),
                slot_number=slot_number,
                ability_id=row.ability_id,
                move_1_id=row.move_1_id,
                move_2_id=row.move_2_id,
                move_3_id=row.move_3_id,
                move_4_id=row.move_4_id,
                nature_id=row.nature_id,
                stat_adjustments=PokemonStatBlockDTO(
                hp=row.hp,
                attack=row.attack,
                defense=row.defense,
                special_attack=row.special_attack,
                special_defense=row.special_defense,
                speed=row.speed,
            )
        ))
        return EditTeamDTO(
            slots=tuple(slots),
            natures=tuple(
                PokemonNatureDTO(nature.id, nature.name, nature.stat_up, nature.stat_down)
                for nature in self.dao.get_natures(session)
            ),
            pokemon_options=tuple(
                PokemonOptionsDTO(pokemon.id, pokemon.name)
                for pokemon in self.dao.get_all_pokemon(session)
            ),
        )

    @staticmethod
    def _generate_pokemon_dto(mon: Pokemon, abilities: list[Ability], moves: list[Move]) -> PokemonDTO:
        return PokemonDTO(
            id=mon.id,
            name=mon.name,
            pokedex_number=mon.pokedex_number,
            type_1=mon.type_1,
            type_2=mon.type_2,
            sprite_path=mon.sprite_path,
            stats=PokemonStatBlockDTO(
                hp=mon.hp,
                attack=mon.attack,
                defense=mon.defense,
                special_attack=mon.special_attack,
                special_defense=mon.special_defense,
                speed=mon.speed,
            ),

            moves=tuple(
                PokemonMoveDTO(m.id, m.name, m.type, m.power, m.stat_type, m.description)
                for m in moves
            ),

            abilities=tuple(
                PokemonAbilityDTO(a.id, a.name, a.description)
                for a in abilities
            )
        )

    def get_pokemon_dto(self, session: Session, pokemon_id: int) -> PokemonDTO | None:
        mon = self.dao.get_pokemon_by_id(session, pokemon_id)
        if mon is None:
            return None
        abilities = self.dao.get_abilities_for_pokemon_ids(session, {pokemon_id}).get(pokemon_id, [])
        moves = self.dao.get_moves_for_pokemon_ids(session, {pokemon_id}).get(pokemon_id, [])
        return self._generate_pokemon_dto(mon, abilities, moves)