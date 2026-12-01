import os
from dotenv import load_dotenv

load_dotenv()

from contextlib import asynccontextmanager
from fastapi.security import OAuth2PasswordRequestForm

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from database import create_db_and_tables, get_session
from models import User, Question, Answer
from datetime import datetime, timezone
from sqlalchemy import Column, JSON, Text

from models import User, Question, Answer

from schemas import UserCreate, UserPublic, Token, QuestionCreate, AnswerCreate

from auth import hash_password, verify_password, create_access_token, get_current_user

DEFAULT_ROLE = os.environ["DEFAULT_ROLE"]

if DEFAULT_ROLE not in {"student", "resident"}:
    raise ValueError("Invalid default role")


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="PeerBoard",
    description="Academic Questions and Answers Platform",
    lifespan=lifespan,
)


@app.post("/register", response_model=UserPublic, status_code=201)
def register(data: UserCreate, session: Session = Depends(get_session)):

    user = User(
        email=data.email.strip().lower(),
        password_hash=hash_password(data.password),
        role=DEFAULT_ROLE,
    )

    session.add(user)

    try:
        session.commit()

    except IntegrityError:
        session.rollback()

        raise HTTPException(409, "Email already registered")

    session.refresh(user)

    return user


@app.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)
):

    email = form.username.strip().lower()

    user = session.exec(select(User).where(User.email == email)).first()

    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"}
        )

    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@app.get("/me", response_model=UserPublic)
def read_profile(current_user: User = Depends(get_current_user)):
    return current_user


# @app.post("/users", response_model=User, status_code=201)
# def create_user(data: UserCreate, session: Session = Depends(get_session)):
#     user = User(name=data.name, email=data.email)

#     session.add(user)

#     try:
#         session.commit()
#         session.refresh(user)
#     except IntegrityError:
#         session.rollback()
#         raise HTTPException(status_code=409, detail="Email already exists")

#     return user


@app.post("/questions", response_model=Question, status_code=201)
def create_question(
    data: QuestionCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if current_user.role != "student":
        raise HTTPException(403, "Students only")

    record = Question(**data.model_dump(), author_id=current_user.id)

    session.add(record)
    session.commit()
    session.refresh(record)

    return record


@app.get("/questions", response_model=list[Question])
def list_questions(session: Session = Depends(get_session)):
    return session.exec(select(Question)).all()


@app.put("/questions/{question_id}", response_model=Question)
def update_question(
    question_id: int,
    data: QuestionCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if current_user.role != "student":
        raise HTTPException(403, "Students only")

    record = session.get(Question, question_id)

    if record is None:
        raise HTTPException(404, "Question not found")

    if record.author_id != current_user.id:
        raise HTTPException(403, "You cannot edit this question")

    for key, value in data.model_dump().items():
        setattr(record, key, value)

    session.add(record)
    session.commit()
    session.refresh(record)

    return record


@app.delete("/questions/{question_id}")
def delete_question(
    question_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):

    if current_user.role != "moderator":
        raise HTTPException(403, "Moderators only")

    record = session.get(Question, question_id)

    if record is None:
        raise HTTPException(404, "Question not found")

    answer = session.exec(
        select(Answer).where(Answer.question_id == question_id)
    ).first()

    if answer is not None:
        raise HTTPException(409, "Cannot delete a question that has answers")

    session.delete(record)
    session.commit()

    return {"message": "Question deleted"}


@app.put("/questions/{question_id}", response_model=Question)
def update_question(
    question_id: int, data: QuestionCreate, session: Session = Depends(get_session)
):
    question = session.get(Question, question_id)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    author = session.get(User, data.author_id)

    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    question.title = data.title
    question.body = data.body
    question.course_code = data.course_code
    question.tags = data.tags
    question.author_id = data.author_id

    question.updated_at = datetime.now(timezone.utc)

    session.add(question)
    session.commit()
    session.refresh(question)

    return question


@app.post("/questions/{question_id}/answers", response_model=Answer, status_code=201)
def add_answer(
    question_id: int,
    data: AnswerCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):

    question = session.get(Question, question_id)

    if question is None:
        raise HTTPException(404, "Question not found")

    record = Answer(body=data.body, question_id=question_id, author_id=current_user.id)

    session.add(record)
    session.commit()
    session.refresh(record)

    return record


@app.get("/questions/{question_id}/answers", response_model=list[Answer])
def get_answers(question_id: int, session: Session = Depends(get_session)):

    answers = session.exec(
        select(Answer)
        .where(Answer.question_id == question_id)
        .order_by(Answer.created_at)
    ).all()

    if not answers:
        raise HTTPException(
            status_code=404, detail="No answers found for this question."
        )

    return answers


@app.post(
    "/questions/{question_id}/accept/{answer_id}",
    response_model=int,
    status_code=201,
)
def accept_answer(
    question_id: int, answer_id: int, session: Session = Depends(get_session)
):

    question = session.get(Question, question_id)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if question.accepted_answer_id is not None:
        raise HTTPException(status_code=409, detail="One Answer already accepted")

    answer = session.get(Answer, answer_id)

    if not answer or answer.question_id != question_id:
        raise HTTPException(
            status_code=404, detail="Answer not found for this question"
        )

    question.accepted_answer_id = answer_id

    session.commit()
    session.refresh(question)

    return question.accepted_answer_id
