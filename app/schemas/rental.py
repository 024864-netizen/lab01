
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class RentalBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bicycle_id: int = Field(gt=0)
    customer_id: int = Field(gt=0)
    start_date: datetime
    end_date: datetime

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("Дата повернення має бути пізніше дати початку")
        return self


class RentalCreate(RentalBase):
    pass


class RentalUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    end_date: datetime | None = None


class RentalPublic(RentalBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
