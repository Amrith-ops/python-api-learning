from pydantic import BaseModel, Field

class ProductCreate(BaseModel):
    name: str = Field(min_length=1 , max_length=100)
    category: str
    price_paise: int = Field(gt=0)

class ProductOut(BaseModel):
    id: int
    name: str
    category: str
    price_paise: int