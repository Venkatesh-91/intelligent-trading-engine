from sqlalchemy import Column, Integer, Float, String, DateTime
from backend.app.data.database import Base


class MarketData(Base):

    __tablename__ = "market_data"

    id = Column(Integer, primary_key=True, index=True)

    symbol = Column(String, nullable=False, index=True)

    timestamp = Column(DateTime, nullable=False, index=True)

    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)

    volume = Column(Float, nullable=False)