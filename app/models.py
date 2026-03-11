# app/models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from database import Base

class Advertisement(Base):
    __tablename__ = "advertisement"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(2000), nullable=False)
    price = Column(String(100), nullable=False)
    author = Column(String(100), nullable=False)
    created_date = Column(DateTime(timezone=True), server_default=func.now())
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    finish_time = Column(DateTime(timezone=True), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "created_date": self.created_date,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "finish_time": self.finish_time.isoformat() if self.finish_time else None,
        }
