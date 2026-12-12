
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.deps import BicycleRepository, CurrentUser, Pagination
from app.schemas.bicycle import BicycleCreate, BicycleUpdate, BicyclePublic
from app.services.bicycle import BicycleService

router = APIRouter(prefix="/bicycles", tags=["Bicycles"])


def get_service(repo: BicycleRepository) -> BicycleService:
    return BicycleService(repo)


Service = Annotated[BicycleService, Depends(get_service)]


@router.get("/", response_model=list[BicyclePublic])
async def list_bicycles(service: Service, page: Pagination) -> list[BicyclePublic]:
    return service.list_bicycles(page["limit"], page["offset"])


@router.get("/{bicycle_id}", response_model=BicyclePublic)
async def get_bicycle(bicycle_id: int, service: Service) -> BicyclePublic:
    item = service.get_bicycle(bicycle_id)
    if item is None:
        raise HTTPException(404, "Велосипед не знайдено")
    return item


@router.post("/", response_model=BicyclePublic, status_code=201)
async def create_bicycle(data: BicycleCreate, service: Service, response: Response) -> BicyclePublic:
    item = service.create_bicycle(data.model_dump())
    response.headers["Location"] = f"/api/v1/bicycles/{item['id']}"
    return item


@router.patch("/{bicycle_id}", response_model=BicyclePublic)
async def update_bicycle(bicycle_id: int, data: BicycleUpdate, service: Service) -> BicyclePublic:
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(400, "Порожнє тіло запиту")
    item = service.update_bicycle(bicycle_id, fields)
    if item is None:
        raise HTTPException(404, "Велосипед не знайдено")
    return item


@router.delete("/{bicycle_id}", status_code=204)
async def delete_bicycle(bicycle_id: int, service: Service) -> None:
    if not service.delete_bicycle(bicycle_id):
        raise HTTPException(404, "Велосипед не знайдено")
    return None
