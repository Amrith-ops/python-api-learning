from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1)
    price_paise: int = Field(gt=0)
    cost_price_paise: int = Field(gt=0)
    stock: int = Field(ge=0)


class ProductUpdate(BaseModel):
    """PATCH body: every field optional, only the ones sent are changed."""
    name: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, min_length=1)
    price_paise: int | None = Field(default=None, gt=0)
    cost_price_paise: int | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)


class ProductOut(BaseModel):
    id: int
    name: str
    category: str
    price_paise: int
    stock: int

    model_config = {"from_attributes": True}

class ProductPage(BaseModel):
    items: list[ProductOut]
    next_cursor: int | None
