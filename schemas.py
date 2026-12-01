
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Authentication schemas

class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    id: int
    email: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str


# Question schemas

class QuestionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    body: str
    course_code: str
    tags: list[str] = Field(default_factory=list)


# Answer schemas

class AnswerCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str
