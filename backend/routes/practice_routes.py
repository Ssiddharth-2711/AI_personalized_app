
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.question import Question
from backend.models.assessment import Assessment
from backend.schemas.practice_schema import PracticeAnswer


router = APIRouter(
    prefix="/practice",
    tags=["Practice"]
)


# --------------------------------
# 1. Get Practice Questions
# --------------------------------

@router.get("/{user_id}")
def get_practice_questions(
    user_id: int,
    db: Session = Depends(get_db)
):

    if user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID"
        )

    questions = db.query(Question).all()

    if not questions:
        raise HTTPException(
            status_code=404,
            detail="No practice questions available"
        )

    practice_questions = []

    for question in questions:
        practice_questions.append({
            "id": question.id,
            "topic": question.topic,
            "question": question.question,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d
        })

    return {
        "practice_questions": practice_questions
    }


# --------------------------------
# 2. Submit Practice Answer
# --------------------------------

@router.post("/submit")
def submit_practice_answer(
    data: PracticeAnswer,
    db: Session = Depends(get_db)
):

    question = db.query(Question).filter(
        Question.id == data.question_id
    ).first()

    if not question:
        raise HTTPException(
            status_code=404,
            detail="Question not found"
        )

    selected = data.selected_answer.strip()

    if not selected:
        raise HTTPException(
            status_code=400,
            detail="Please select an answer"
        )

    options = {
        "A": question.option_a,
        "B": question.option_b,
        "C": question.option_c,
        "D": question.option_d
    }

    selected_normalized = selected.upper()

    if selected_normalized in options:
        selected_normalized = options[selected_normalized]

    is_correct = (
        selected_normalized.strip().lower()
        == question.correct_answer.strip().lower()
    )

    score = 1 if is_correct else 0

    assessment = Assessment(
        user_id=data.user_id,
        topic=question.topic,
        question=question.question,
        selected_answer=selected,
        correct_answer=question.correct_answer,
        score=score
    )

    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return {
        "message": "Answer submitted successfully",
        "result": "Correct" if is_correct else "Incorrect",
        "correct_answer": question.correct_answer,
        "score": score
    }
