
from app.repos.customer import CustomerRepo


class CustomerService:
    def __init__(self, repo: CustomerRepo):
        self.repo = repo

    def list_customers(self, limit: int, offset: int) -> list[dict]:
        return self.repo.list(limit, offset)

    def get_customer(self, customer_id: int) -> dict | None:
        return self.repo.get(customer_id)

    def create_customer(self, data: dict) -> dict:
        return self.repo.create(data)

    def update_customer(self, customer_id: int, data: dict) -> dict | None:
        return self.repo.update(customer_id, data)

    def delete_customer(self, customer_id: int) -> bool:
        return self.repo.delete(customer_id)
