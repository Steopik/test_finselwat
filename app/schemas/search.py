from pydantic import BaseModel, field_validator
from datetime import datetime


class SearchRequest(BaseModel):
    StartDate: datetime
    EndDate: datetime
    Limit: int
    Offset: int

    @field_validator('StartDate', 'EndDate', mode='before')
    @classmethod
    def parse_z_suffix(cls, v):
        if isinstance(v, str) and v.endswith('Z'):
            return v[:-1] + '+00:00'
        return v