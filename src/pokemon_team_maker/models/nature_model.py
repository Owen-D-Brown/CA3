from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base

# ORM / DTO model for the Natures table
class Nature(Base):
    __tablename__ = "natures"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    stat_up: Mapped[str] = mapped_column(String, nullable=False)
    stat_down: Mapped[str] = mapped_column(String, nullable=False)
