from pydantic import BaseModel
from typing import List
from .transaction import Transaction


class TransactionsData(BaseModel):
    Transactions: List[Transaction]
    Count: int