
from app.repos import store


class CustomerRepo:
    def list(self, limit: int = 20, offset: int = 0) -> list[dict]:
        items = list(store.customers.values())
        return items[offset:offset + limit]

    def get(self, customer_id: int) -> dict | None:
        return store.customers.get(customer_id)

    def create(self, data: dict) -> dict:
        store.counters["customer"] += 1
        item = {"id": store.counters["customer"], **data}
        store.customers[item["id"]] = item
        return item

    def update(self, customer_id: int, data: dict) -> dict | None:
        item = self.get(customer_id)
        if item is None:
            return None
        item.update(data)
        return item

    def delete(self, customer_id: int) -> bool:
        return store.customers.pop(customer_id, None) is not None
