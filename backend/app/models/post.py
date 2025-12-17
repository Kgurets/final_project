from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship  # <-- ЭТО ВАЖНО!
from sqlalchemy.sql import func
from ..core.database import Base

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    author = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete")
    favorites = relationship("Favorite", back_populates="post", cascade="all, delete")
    ratings = relationship("Rating", back_populates="post", cascade="all, delete")
    
    def __repr__(self):
        return f"<Post(id={self.id}, title='{self.title}')>"