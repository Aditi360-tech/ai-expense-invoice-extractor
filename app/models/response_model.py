from pydantic import BaseModel
from typing import List, Optional

class Item(BaseModel):
    name: Optional[str]
    price: Optional[str]

class ExpenseResponse(BaseModel):
    success: bool
    data: dict