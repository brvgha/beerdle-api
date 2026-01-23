from pydantic import BaseModel
from typing import Optional
from datetime import date

class DoneBeer(BaseModel):
    date: str
    name: str
    alias: Optional[str] = None
    type: Optional[str] = None
    origin: Optional[str] = None
    alcohol_content: Optional[str] = None
    description: Optional[str] = None
    region: Optional[str] = None

    class Config:
        from_attributes = True