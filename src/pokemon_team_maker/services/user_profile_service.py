from dataclasses import dataclass
from enum import Enum, auto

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
    nickname: str | None

@dataclass(frozen=True)
class ProfileView:
    user: UserProfile
    team: tuple[TeamMember, ...]

class UserStatus(Enum):
    PUBLIC = auto()
    PRIVATE = auto()
    INVALID = auto()

@dataclass(frozen=True)
class UserResult:
    status: UserStatus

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
                mon.sprite_path,
                tp.nickname
            )
            for tp, mon in rows)

        return ProfileView(
            UserProfile(user.id, user.username, user.is_public),
            team
        )

    def get_by_username(self, db: Session, username: str) -> tuple[UserResult, UserProfile | None]:
        user = self.user_dao.get_by_username(db, username)
        if user is None:
            return UserResult(UserStatus.INVALID), None
        elif not user.is_public:
            return UserResult(UserStatus.PRIVATE), None
        else:
            return UserResult(UserStatus.PUBLIC), UserProfile(id=user.id, username=user.username, is_public=user.is_public)
