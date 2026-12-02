from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base

# ORM / DTO model for the Moves table
class Move(Base):
    __tablename__ = "moves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    power: Mapped[int] = mapped_column(Integer, nullable=False)
    stat_type: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
