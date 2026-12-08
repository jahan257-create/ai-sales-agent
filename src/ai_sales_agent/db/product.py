import uuid

from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Enum as SAEnum,
    Numeric,
    String,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from ai_sales_agent.db.base import Base, TimestampMixin
from ai_sales_agent.db.enums import Category
from pgvector.sqlalchemy import Vector



class Product(TimestampMixin, Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint(
            "price > 0",
            name="price_positive",
        ),
        CheckConstraint(
            "stock >= 0",
            name="stock_not_negative",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    slug: Mapped[str] = mapped_column(
        String(160),
        unique=True,
        index=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    brand: Mapped[str] = mapped_column(
        String(100),
        index=True,
        nullable=False,
    )

    category: Mapped[Category] = mapped_column(
        SAEnum(
            Category,
            name="product_category",
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ],
        ),
        index=True,
        nullable=False,
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    stock: Mapped[int] = mapped_column(
        nullable=False,
    )

    warranty_months: Mapped[int] = mapped_column(
        nullable=False,
    )

    specs: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(768),
        nullable=True,
    )

    @property
    def in_stock(self) -> bool:
        return self.stock > 0