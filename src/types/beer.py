from sqlalchemy import Column, String
from src.utils.utils import Base

class Beer(Base):
    __tablename__ = "beers"
    name = Column(String(100), primary_key=True, index=True)
    alias = Column(String(100))
    type = Column(String(30))
    origin = Column(String(60))
    alcohol_content = Column(String(6))
    description = Column(String(255))
    region = Column(String(30))