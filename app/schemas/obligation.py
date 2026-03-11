from pydantic import BaseModel
from datetime import datetime
from typing import List
from .tax import Tax


class Obligation(BaseModel):
    Type: int
    StartDate: datetime
    EndDate: datetime
    ActDate: datetime
    ActNumber: str
    Taxs: List[Tax]