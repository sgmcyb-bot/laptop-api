from typing import Optional
from sqlmodel import Field, SQLModel, create_engine, Session

class LaptopCache(SQLModel, table=True):
    model_number: str = Field(primary_key=True, index=True)
    model_name: Optional[str] = None
    price: Optional[str] = None
    processor: Optional[str] = None
    ram: Optional[str] = None
    storage: Optional[str] = None
    display: Optional[str] = None
    graphics: Optional[str] = None
    os: Optional[str] = None
    source_url: Optional[str] = None

sqlite_file_name = "laptop_api.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)
