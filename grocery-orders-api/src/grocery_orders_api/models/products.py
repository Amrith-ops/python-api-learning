from dataclasses import dataclass

@dataclass
class Product:
    id: int
    name: str               # a category can have multiple products
    category: str           # e.g. dairy, bakery, produce
    price_paise: int        # selling price
    cost_price_paise: int   # internal only, never in ProductOut
    stock: int              # available quantity in warehouse, can be 0 or more