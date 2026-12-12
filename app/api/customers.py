
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.deps import CustomerRepository, Pagination
from app.schemas.customer import CustomerCreate, CustomerPublic
from app.services.customer import CustomerService

router = APIRouter(prefix="/customers", tags=["Customers"])


def get_service(repo: CustomerRepository) -> CustomerService:
    return CustomerService(repo)


Service = Annotated[CustomerService, Depends(get_service)]


@router.get("/", response_model=list[CustomerPublic])
async def list_customers(
    service: Service,
    page: Pagination
) -> list[CustomerPublic]:
    return service.list_customers(page["limit"], page["offset"])


@router.get("/{customer_id}", response_model=CustomerPublic)
async def get_customer(
    customer_id: int,
    service: Service
) -> CustomerPublic:
    item = service.get_customer(customer_id)
    if item is None:
        raise HTTPException(404, "Клієнта не знайдено")
    return item


@router.post("/", response_model=CustomerPublic, status_code=201)
async def create_customer(
    data: CustomerCreate,
    service: Service,
    response: Response
) -> CustomerPublic:
    item = service.create_customer(data.model_dump())
    response.headers["Location"] = f"/api/v1/customers/{item['id']}"
    return item
