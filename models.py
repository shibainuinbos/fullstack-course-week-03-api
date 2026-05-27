from sqlalchemy import Column, Integer, String
from database import Base

class Book(Base):
    __tablename__ = "books"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Columns
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    status = Column(String, nullable=False)  # e.g., "reading", "completed", "plan to read"
    
    # Nullable Column
    rating = Column(Integer, nullable=True)  # rating out of 5, can be null if unrated
