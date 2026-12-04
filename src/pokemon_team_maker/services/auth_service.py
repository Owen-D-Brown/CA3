from dataclasses import dataclass
from enum import Enum, auto

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..app_logging import AppLogger
from ..password_validator import hash_password, verify_password
from ..models.login_attempt_model import LoginAttempt
from ..models.user_model import User
from ..repositories.login_attempts_repository import LoginRepository
from ..repositories.users_repository import UsersRepository


logger = AppLogger("pokemon_team_maker")


# Enums for returning auth_service operation status back up to controller.
class RegisterStatus(Enum):
    CREATED = auto()
    DUPLICATE = auto()
    DB_ERROR = auto()

class AuthStatus(Enum):
    SUCCESS = auto()
    INVALID_CREDENTIALS = auto()

@dataclass(frozen=True)
class RegisterResult:
    status: RegisterStatus
    user_id: int | None = None

@dataclass(frozen=True)
class AuthResult:
    status: AuthStatus
    user_id: int | None = None

DUMMY_PASSWORD_HASH = hash_password("dummy-password-for-timing-comparison")

class AuthService:
    def __init__(self, user_dao: UsersRepository, login_dao: LoginRepository) -> None:
        self.user_dao = user_dao
        self.login_dao = login_dao

    def register_user(self, db: Session, username: str, email: str, password: str) -> RegisterResult:
        if self.user_dao.get_by_username(db, username) is not None:
            return RegisterResult(RegisterStatus.DUPLICATE)

        """ Don't check for duplicate emails to invoke the logging - would be naturally possible on a multithreaded app
        if self.user_dao.get_by_email(db, email) is not None:
            return RegisterResult(RegisterStatus.DUPLICATE)
        """
        user = User(username=username, email=email, password=hash_password(password), is_public=True, )

        # Interesting example of insecure logging here, this can log the password hash on a failed transaction
        try:
            self.user_dao.create_user(db, user)
            db.commit()
        except SQLAlchemyError as error:
            db.rollback()
            logger.error("registration_db_error username=%s error=%s", username, error)
            return RegisterResult(RegisterStatus.DB_ERROR)

        return RegisterResult(RegisterStatus.CREATED, user.id)

    # Authenticate a user attempting to log in against the database. LoginAttempt fields must be passed as keywords for clarity
    def authenticate(self, db: Session, username: str, password: str, *, ip_address: str, timestamp: str) -> AuthResult:

        # Get a User or None, compare against User.password hash or dummy hash, store result as bool
        # Using the Argon2id Py Library's compare implementation - is constant time.
        login_target = self.user_dao.get_by_username(db, username)
        stored_hash = login_target.password if login_target is not None else DUMMY_PASSWORD_HASH
        password_correct = verify_password(stored_hash, password)

        success = login_target is not None and password_correct
        self.login_dao.write_attempt(session=db, attempt=LoginAttempt(ip_address=ip_address, username=username, success=success, timestamp=timestamp))
        db.commit()

        if success:
            return AuthResult(AuthStatus.SUCCESS, login_target.id)
        else:
            return AuthResult(AuthStatus.INVALID_CREDENTIALS)
