from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.question import Question
from backend.schemas.question_schema import QuestionCreate


router = APIRouter(
    prefix="/questions",
    tags=["Questions"]
)


@router.post("/")
def create_question(
    question: QuestionCreate,
    db: Session = Depends(get_db)
):

    new_question = Question(
        topic=question.topic,
        question=question.question,
        option_a=question.option_a,
        option_b=question.option_b,
        option_c=question.option_c,
        option_d=question.option_d,
        correct_answer=question.correct_answer
    )

    db.add(new_question)
    db.commit()
    db.refresh(new_question)

    return new_question


@router.get("/{topic}")
def get_questions(
    topic: str,
    db: Session = Depends(get_db)
):

    questions = (
        db.query(Question)
        .filter(Question.topic == topic)
        .all()
    )

    return questions