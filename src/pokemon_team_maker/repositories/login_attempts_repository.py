from sqlalchemy.orm import Session

from ..models.login_attempt_model import LoginAttempt


# DAO Object for accessing table. Needs a DB session passed to it.
class LoginRepository:
    def write_attempt(self, session: Session, attempt: LoginAttempt) -> LoginAttempt:
        session.add(attempt)
        return attempt
