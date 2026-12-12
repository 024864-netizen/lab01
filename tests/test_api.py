
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.api.deps import get_bicycle_repo
from app.repos.bicycle import BicycleRepo
from app.repos import store


@pytest.fixture(autouse=True)
def clear_store():
    store.bicycles.clear()
    store.customers.clear()
    store.rentals.clear()
    store.counters.update(bicycle=0, customer=0, rental=0)
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()

import pytest_asyncio


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac

@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_create_bicycle(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert "Location" in response.headers


@pytest.mark.asyncio
async def test_bicycle_no_internal_fields(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    assert "password" not in response.json()


@pytest.mark.asyncio
async def test_bicycle_invalid_year(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 1990, "price_per_day": 500
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_extra_field(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500,
        "unknown": "value"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_not_found(client):
    response = await client.get("/api/v1/bicycles/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_bicycle(client):
    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    bicycle_id = created.json()["id"]
    response = await client.delete(f"/api/v1/bicycles/{bicycle_id}")
    assert response.status_code == 204
    assert response.content == b""


@pytest.mark.asyncio
async def test_patch_preserves_fields(client):
    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    bicycle_id = created.json()["id"]
    response = await client.patch(
        f"/api/v1/bicycles/{bicycle_id}",
        json={"price_per_day": 600}
    )
    assert response.status_code == 200
    assert response.json()["brand"] == "Trek"
    assert response.json()["price_per_day"] == 600


@pytest.mark.asyncio
async def test_empty_patch(client):
    created = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    response = await client.patch(
        f"/api/v1/bicycles/{created.json()['id']}",
        json={}
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_list_bicycles(client):
    response = await client.get("/api/v1/bicycles/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_pagination_limit_validation(client):
    response = await client.get("/api/v1/bicycles/?limit=0")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_bicycle_response_model(client):
    response = await client.post("/api/v1/bicycles/", json={
        "brand": "Trek", "model": "Marlin",
        "year": 2024, "price_per_day": 500
    })
    assert set(response.json()) == {
        "id", "brand", "model", "year", "price_per_day", "is_available"
    }
