
from uuid import UUID
from ai_sales_agent.auth.dependencies import AdminDep
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from ai_sales_agent.db.dependencies import get_db
from ai_sales_agent.db.dependencies import ProductServiceDep
from ai_sales_agent.shemas.product import (
    ProductCreate,
    ProductRead,
    ProductUpdate,
    ProductFilters,
    ProductPage,
)
from ai_sales_agent.core.exceptions.errors import (
    NotFoundError,
    ConflictError,
)
from ai_sales_agent.auth.dependencies import  CurrentUserDep

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

ProductFiltersDep = Annotated[
    ProductFilters,
    Depends()
]

@router.post(
    "",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
)

async def create_product(
    data: ProductCreate,
    service: ProductServiceDep,
    current_user: AdminDep,
):

    try:
        return await service.create_product(data)
    except ConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


@router.get(
    "",
    response_model=ProductPage,
)
async def get_all_products(
    filters: ProductFiltersDep,
    service: ProductServiceDep,
    current_user:CurrentUserDep,
):
    return await service.get_all_products(filters)

@router.get(
    "/{product_id}",
    response_model=ProductRead,
)
async def get_product(
    product_id: UUID,
    service: ProductServiceDep,
    current_user: CurrentUserDep,
):
    try:
        return await service.get_product(product_id)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.patch(
    "/{product_id}",
    response_model=ProductRead,
)
async def update_product(
    product_id: UUID,
    data: ProductUpdate,
    service: ProductServiceDep,
    current_user: AdminDep,
):

    try:
        return await service.update_product(product_id, data)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_product(
    product_id: UUID,
    service: ProductServiceDep,
    current_user: AdminDep,
):

    try:
        await service.delete_product(product_id)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
