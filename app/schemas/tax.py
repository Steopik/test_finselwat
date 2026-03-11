from pydantic import BaseModel
from decimal import Decimal


class Tax(BaseModel):
    Number: str
    NameTax: str
    Amount: Decimal
    PennyAmount: Decimal