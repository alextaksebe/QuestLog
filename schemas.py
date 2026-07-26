from enum import Enum
from fastapi import Form
from pydantic import BaseModel
from pydantic import EmailStr, Field
from typing import Literal
from pydantic_core.core_schema import LiteralSchema


class UserCreate(BaseModel):
    username: str = Field (min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=5)
    confirm_password: str

    @classmethod
    def as_form(
            cls,
            username: str = Form(...),
            email: EmailStr = Form(...),
            password: str = Form(...),
            confirm_password: str = Form(...)
    ):
        return cls(
        username=username,
        email=email,
        password=password,
        confirm_password=confirm_password
        )

class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @classmethod
    def as_form(
            cls,
            email: EmailStr = Form(...),
            password: str = Form(...)
    ):
        return cls(
        email=email,
        password=password,
        )

class Difficulty(str, Enum):
    easy = "easy",
    medium = "medium",
    hard = "hard"

class AddQuest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3)
    difficulty: Difficulty
    category_quest: int

    @classmethod
    def as_form(
            cls,
            title: str = Form(...),
            description: str = Form(...),
            difficulty: Difficulty = Form(...),
            category_quest: int = Form(None),
    ):
        return cls(
            title=title,
            description=description,
            difficulty=difficulty,
            category_quest=category_quest,
        )

class EditQuest(AddQuest):
    pass
