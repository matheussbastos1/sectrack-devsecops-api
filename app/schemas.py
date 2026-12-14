from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class IncidentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., min_length=3, max_length=120)
    description: str = Field(..., min_length=5, max_length=1000)
    severity: Literal["low", "medium", "high", "critical"]
    
class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    severity: Literal["low", "medium", "high", "critical"]
    created_at: str
    
