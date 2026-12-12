
from app.repos import store


class RentalRepo:
    def list(self) -> list[dict]:
        return list(store.rentals.values())

    def get(self, rental_id: int) -> dict | None:
        return store.rentals.get(rental_id)

    def create(self, data: dict) -> dict:
        store.counters["rental"] += 1
        item = {"id": store.counters["rental"], **data}
        store.rentals[item["id"]] = item
        return item

    def update(self, rental_id: int, data: dict) -> dict | None:
        item = self.get(rental_id)
        if item is None:
            return None
        item.update(data)
        return item

    def delete(self, rental_id: int) -> bool:
        return store.rentals.pop(rental_id, None) is not None
