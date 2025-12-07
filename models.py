from pydantic import BaseModel
from typing import Optional, List

class LaptopDetails(BaseModel):
    model_name: str
    price: Optional[str] = None
    processor: Optional[str] = None
    ram: Optional[str] = None
    storage: Optional[str] = None
    display: Optional[str] = None
    graphics: Optional[str] = None
    os: Optional[str] = None
    source_url: str
    suggestions: List[str] = [] # For disambiguation chips

class SearchQuery(BaseModel):
    model_number: str
