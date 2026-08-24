from sqlalchemy import Column, String, Integer, TIMESTAMP, ForeignKey, Boolean, func
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    level = Column(Integer, default=1)
    xp = Column(Integer, default=0)
    required_xp = Column(Integer, default=100)
    created_at = Column(TIMESTAMP, server_default=func.now())


class Quest(Base):
    __tablename__ = "quests"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String)
    difficulty = Column(String, nullable=False)
    reward_xp = Column(Integer, default=10)
    is_done = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(TIMESTAMP, server_default=func.now())
    category_id = Column(Integer, ForeignKey("categories.id"))
    category = relationship("Category")
    user = relationship("User")

class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    level = Column(Integer, default=1)
    xp = Column(Integer, default=0)
    required_xp = Column(Integer, default=100)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User")
