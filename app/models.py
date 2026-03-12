# app/models.py
from sqlalchemy import Column, Integer, Float, Numeric, String, Boolean, DateTime, func
from database import Base

class Advertisement(Base):
    __tablename__ = "advertisement"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(String(2000), nullable=False)
    price = Column(Integer, nullable=False)
    author = Column(String(100), nullable=False)
    created_date = Column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "created_date": self.created_date,
        }
