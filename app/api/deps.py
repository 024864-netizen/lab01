
from typing import Annotated, Generator

from fastapi import Depends, Header, HTTPException, Query

from app.repos.bicycle import BicycleRepo
from app.repos.customer import CustomerRepo
from app.repos.rental import RentalRepo


def get_bicycle_repo() -> Generator[BicycleRepo, None, None]:
    repo = BicycleRepo()
    try:
        yield repo
    finally:
        pass


def get_customer_repo() -> Generator[CustomerRepo, None, None]:
    repo = CustomerRepo()
    try:
        yield repo
    finally:
        pass


def get_rental_repo() -> Generator[RentalRepo, None, None]:
    repo = RentalRepo()
    try:
        yield repo
    finally:
        pass


def get_current_user(
    x_api_key: Annotated[str | None, Header()] = None,
) -> str:
    if x_api_key != "lab02-secret-key":
        raise HTTPException(
            status_code=401,
            detail="Необхідна авторизація"
        )
    return "admin"


def pagination(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict[str, int]:
    return {"limit": limit, "offset": offset}


BicycleRepository = Annotated[BicycleRepo, Depends(get_bicycle_repo)]
CustomerRepository = Annotated[CustomerRepo, Depends(get_customer_repo)]
RentalRepository = Annotated[RentalRepo, Depends(get_rental_repo)]
CurrentUser = Annotated[str, Depends(get_current_user)]
Pagination = Annotated[dict[str, int], Depends(pagination)]
