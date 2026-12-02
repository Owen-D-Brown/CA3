from dataclasses import dataclass

from sqlalchemy.orm import Session

from ..repositories.team_pokemon_repository import TeamPokemonRepository
from ..repositories.users_repository import UsersRepository


@dataclass(frozen=True)
class UserProfile:
    id: int
    username: str
    is_public: bool

@dataclass(frozen=True)
class TeamMember:
    slot_number: int
    name: str
    pokedex_number: int
    sprite_path: str | None

@dataclass(frozen=True)
class ProfileView:
    user: UserProfile
    team: tuple[TeamMember, ...]

class UserProfileService:

    def __init__(self, user_dao: UsersRepository, team_dao: TeamPokemonRepository) -> None:
        self.user_dao = user_dao
        self.team_dao = team_dao

    def get_profile(self, db: Session, user_id: int) -> ProfileView | None:
        user = self.user_dao.get_by_id(session=db, user_id=user_id)
        if user is None:
            return None
        rows = self.team_dao.list_by_user_id(session=db, user_id=user_id)
        team = tuple(TeamMember(
                tp.slot_number,
                mon.name,
                mon.pokedex_number,
                mon.sprite_path
            )
            for tp, mon in rows)

        return ProfileView(
            UserProfile(user.id, user.username, user.is_public),
            team
        )
