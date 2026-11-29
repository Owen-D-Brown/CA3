from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.user_model import User

# DAO Object for interacting with the users table. Needs the DB session passed to it.
class UsersRepository:
    def get_by_id(self, session: Session, user_id: int) -> User | None:
        return session.get(User, user_id)

    def get_by_username(self, session: Session, username: str) -> User | None:
        stmt = select(User).where(User.username == username)
        return session.scalar(stmt)

    def get_by_email(self, session: Session, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return session.scalar(stmt)

    def create_user(self, session: Session, user: User) -> User:
        session.add(user)
        session.flush()
        return user
