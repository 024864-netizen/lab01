
from app.repos import store


class BicycleRepo:
    def list(self, limit: int = 20, offset: int = 0) -> list[dict]:
        items = list(store.bicycles.values())
        return items[offset:offset + limit]

    def get(self, bicycle_id: int) -> dict | None:
        return store.bicycles.get(bicycle_id)

    def create(self, data: dict) -> dict:
        store.counters["bicycle"] += 1
        item = {"id": store.counters["bicycle"], **data}
        store.bicycles[item["id"]] = item
        return item

    def update(self, bicycle_id: int, data: dict) -> dict | None:
        item = self.get(bicycle_id)
        if item is None:
            return None
        item.update(data)
        return item

    def delete(self, bicycle_id: int) -> bool:
        return store.bicycles.pop(bicycle_id, None) is not None
