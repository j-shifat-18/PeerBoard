
from sqlmodel import SQLModel, Field
from sqlalchemy import Column, JSON


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    email: str = Field(
        index=True,
        unique=True
    )

    password_hash: str
    role: str


class Question(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    title: str
    body: str
    course_code: str

    tags: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON)
    )

    author_id: int = Field(foreign_key="user.id")


class Answer(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    body: str

    question_id: int = Field(
        foreign_key="question.id"
    )

    author_id: int = Field(
        foreign_key="user.id"
    )
