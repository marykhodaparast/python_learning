from sqlalchemy import ForeignKey, DateTime, Boolean
from database import Base
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship

class ProductTag(Base):
    __tablename__ = "product_tag_assignments"

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id")
    )

    tag_id: Mapped[int] = mapped_column(
        ForeignKey("tags.id")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    product: Mapped["Product"] = relationship(
        back_populates="product_tag_assignments"
    )
    tag: Mapped["Tag"] = relationship(
        back_populates="product_tag_assignments"
    )
    user: Mapped["User"] = relationship(
        back_populates="product_tag_assignments"
    )