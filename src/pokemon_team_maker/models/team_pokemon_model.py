from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base

# ORM / DTO model for the Team Pokemon table
class TeamPokemon(Base):
    __tablename__ = "team_pokemon"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    slot_number: Mapped[int] = mapped_column(Integer, nullable=False)
    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemon.id"), nullable=False)
    nickname: Mapped[str | None] = mapped_column(String, nullable=True)

    ability_id: Mapped[int] = mapped_column(ForeignKey("abilities.id"), nullable=False)
    nature_id: Mapped[int] = mapped_column(ForeignKey("natures.id"), nullable=False)

    move_1_id: Mapped[int | None] = mapped_column(ForeignKey("moves.id"))
    move_2_id: Mapped[int | None] = mapped_column(ForeignKey("moves.id"))
    move_3_id: Mapped[int | None] = mapped_column(ForeignKey("moves.id"))
    move_4_id: Mapped[int | None] = mapped_column(ForeignKey("moves.id"))

    # Invested points, not total stats (0-32 each).
    hp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attack: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    defense: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    special_attack: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    special_defense: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    speed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
