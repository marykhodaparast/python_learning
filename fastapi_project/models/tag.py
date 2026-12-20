from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
from .associations import product_tags

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    products: Mapped[list["Product"]] = relationship(
       secondary=product_tags,
       back_populates="tags"
    )
    product_tag_assignments: Mapped[list["ProductTag"]] = relationship(
       back_populates="tag"
    )