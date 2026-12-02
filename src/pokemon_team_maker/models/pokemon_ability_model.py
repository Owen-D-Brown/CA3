from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from .base_model import Base

# ORM / DTO model for the Pokemon Abilities join table
class PokemonAbility(Base):
    __tablename__ = "pokemon_abilities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(
        ForeignKey("pokemon.id", ondelete="CASCADE"), nullable=False
    )
    ability_id: Mapped[int] = mapped_column(
        ForeignKey("abilities.id", ondelete="CASCADE"), nullable=False
    )
