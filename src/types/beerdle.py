from sqlalchemy import Column, String, Date
from src.utils.utils import Base

class DailyBeer(Base):
    __tablename__ = "todaysBeer"
    date = Column(Date, primary_key=True)
    name = Column(String(100))
    alias = Column(String(100))
    type = Column(String(30))
    origin = Column(String(60))
    alcohol_content = Column(String(6))
    description = Column(String(255))
    region = Column(String(30))
    