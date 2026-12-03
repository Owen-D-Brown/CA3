"""
team dto
    natures dto list/tuple
    team
        team slot dto
            pokemon dto
                abilitiy dto list
                move dto list
            ids
            invest_stats: stat block dto
            total_stats: stat block dto
    PokemonChoice DTO list
    stat budget


"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PokemonAbilityDTO:
    id: int
    name: str
    description: str

@dataclass(frozen=True)
class PokemonMoveDTO:
    id: int
    name: str
    type: str
    power: int
    stat_type: str
    description: str

@dataclass(frozen=True)
class PokemonStatBlockDTO:
    hp: int
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    speed: int

@dataclass(frozen=True)
class PokemonNatureDTO:
    id: int
    name: str
    stat_up: str
    stat_down: str

@dataclass(frozen=True)
class PokemonDTO:
    id: int
    name: str
    pokedex_number: int
    type_1: str
    type_2: str | None
    sprite_path: str | None
    stats: PokemonStatBlockDTO
    moves: tuple[PokemonMoveDTO, ...]
    abilities: tuple[PokemonAbilityDTO, ...]

@dataclass(frozen=True)
class StatRowDTO:
    name: str
    base: int
    investment: int
    total: int


@dataclass(frozen=True)
class TeamSlotDTO:
    pokemon: PokemonDTO | None
    ability_id: int | None
    nickname: str | None
    slot_number: int
    move_1_id: int | None
    move_2_id: int | None
    move_3_id: int | None
    move_4_id: int | None
    nature_id: int | None

    def _get_move_by_id(self, move_id: int | None) -> PokemonMoveDTO | None:
        if self.pokemon is None or move_id is None:
            return None

        for move in self.pokemon.moves:
            if move.id == move_id:
                return move

        return None


    @property
    def ability(self) -> PokemonAbilityDTO | None:
        if self.pokemon is None:
            return None
        for ability in self.pokemon.abilities:
            if ability.id == self.ability_id:
                return ability
        return None


    @property
    def move_1(self) -> PokemonMoveDTO | None:
        return self._get_move_by_id(self.move_1_id)

    @property
    def move_2(self) -> PokemonMoveDTO | None:
        return self._get_move_by_id(self.move_2_id)

    @property
    def move_3(self) -> PokemonMoveDTO | None:
        return self._get_move_by_id(self.move_3_id)

    @property
    def move_4(self) -> PokemonMoveDTO | None:
        return self._get_move_by_id(self.move_4_id)

    @property
    def move_ids(self) -> tuple[int | None, int | None, int | None, int | None]:
        return (self.move_1_id, self.move_2_id, self.move_3_id, self.move_4_id)

    @property
    def base_stats(self) -> PokemonStatBlockDTO | None:
        return self.pokemon.stats if self.pokemon is not None else None

    stat_adjustments: PokemonStatBlockDTO
    stat_budget = 66
    stat_max = 32

    @property
    def total_stats(self) -> PokemonStatBlockDTO | None:
        base = self.base_stats
        adjust = self.stat_adjustments
        return PokemonStatBlockDTO(
            hp=base.hp + adjust.hp,
            attack=base.attack + adjust.attack,
            defense=base.defense + adjust.defense,
            special_attack=base.special_attack + adjust.special_attack,
            special_defense=base.special_defense + adjust.special_defense,
            speed=base.speed + adjust.speed,
        ) if self.pokemon is not None else None


    @property
    def remaining_budget(self) -> int | None:
        a = self.stat_adjustments
        spent = a.hp + a.attack + a.defense + a.special_attack + a.special_defense + a.speed
        return self.stat_budget - spent if self.pokemon is not None else None

    @property
    def stat_rows(self) -> tuple[StatRowDTO, ...] | None:

        return (
            StatRowDTO("hp", self.pokemon.stats.hp, self.stat_adjustments.hp, self.total_stats.hp),

            StatRowDTO("attack", self.pokemon.stats.attack, self.stat_adjustments.attack, self.total_stats.attack),

            StatRowDTO("defense", self.pokemon.stats.defense, self.stat_adjustments.defense, self.total_stats.defense),

            StatRowDTO("special_attack", self.pokemon.stats.special_attack, self.stat_adjustments.special_attack, self.total_stats.special_attack),

            StatRowDTO("special_defense", self.pokemon.stats.special_defense, self.stat_adjustments.special_defense, self.total_stats.special_defense),

            StatRowDTO("speed", self.pokemon.stats.speed, self.stat_adjustments.speed, self.total_stats.speed)
        ) if self.pokemon is not None else None

@dataclass(frozen=True)
class PokemonOptionsDTO:
    id: int
    name: str

@dataclass(frozen=True)
class EditTeamDTO:
    slots: tuple[TeamSlotDTO, ...]
    natures: tuple[PokemonNatureDTO, ...]
    pokemon_options: tuple[PokemonOptionsDTO, ...]

@dataclass(frozen=True)
class TeamSlotInputDTO:
    slot_number: int
    pokemon_id: int
    nickname: str | None
    ability_id: int
    nature_id: int
    moves: tuple[int, ...]
    stats: PokemonStatBlockDTO

@dataclass(frozen=True)
class EditTeamInputDTO:
    slots: tuple[TeamSlotInputDTO, ...]
