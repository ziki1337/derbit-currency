from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from app.database.base import Base


class TrackedTicker(Base):
    __tablename__ = "tracked_tickers"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
