
from decimal import Decimal
from datetime import datetime
from uuid import UUID
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ai_sales_agent.db.enums import Category


class ProductBase(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    brand: str = Field(min_length=1, max_length=100)
    category: Category
    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    stock: int = Field(ge=0)
    warranty_months: int = Field(default=12, ge=0)
    specs: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True


class ProductCreate(ProductBase):
    slug: str = Field(
        min_length=1,
        max_length=160,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )


class ProductUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )
    brand: str | None = Field(default=None, max_length=100)
    category: Category | None = None
    price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    stock: int | None = Field(default=None, ge=0)
    warranty_months: int | None = Field(default=None, ge=0)
    specs: dict[str, Any] | None = None
    is_active: bool | None = None


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    in_stock: bool
    created_at: datetime
    updated_at: datetime


class ProductFilters(BaseModel):

    search: str | None = None

    category: Category | None = None

    min_price: Decimal | None = Field(
        default=None,
        ge=0
    )

    max_price: Decimal | None = Field(
        default=None,
        ge=0
    )

    min_stock: int | None = Field(
        default=None,
        ge=0
    )

    max_stock: int | None = Field(
        default=None,
        ge=0
    )

    page: int = Field(
        default=1,
        ge=1
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=100
    )

class ProductPage(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    limit: int
    pages: int