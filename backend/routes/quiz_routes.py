
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.question import Question
from backend.models.assessment import Assessment
from backend.schemas.quiz_schema import QuizRequest, QuizSubmission


router = APIRouter(
    prefix="/quiz",
    tags=["Quiz"]
)


def find_topic(user_input: str, db: Session):
    text = user_input.lower().strip()

    topics = (
        db.query(Question.topic)
        .distinct()
        .all()
    )

    for topic_tuple in topics:
        topic = topic_tuple[0]

        if topic.lower() in text:
            return topic

    return None


@router.post("/generate")
def generate_quiz(
    request: QuizRequest,
    db: Session = Depends(get_db)
):
    topic = find_topic(request.topic, db)

    if not topic:
        return {
            "topic": request.topic,
            "total_questions": 0,
            "questions": [],
            "message": "Topic not found. Try KNN, SVM, or Decision Tree."
        }

    questions = (
        db.query(Question)
        .filter(Question.topic == topic)
        .limit(request.number_of_questions)
        .all()
    )

    quiz = []

    for question in questions:
        quiz.append({
            "id": question.id,
            "topic": question.topic,
            "question": question.question,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d
        })

    return {
        "topic": topic,
        "total_questions": len(quiz),
        "questions": quiz
    }


@router.post("/submit")
def submit_quiz(
    submission: QuizSubmission,
    db: Session = Depends(get_db)
):
    if not submission.answers:
        raise HTTPException(
            status_code=400,
            detail="Please submit at least one answer."
        )

    question_ids = [
        answer.question_id
        for answer in submission.answers
    ]

    if len(question_ids) != len(set(question_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate question IDs are not allowed."
        )

    questions = (
        db.query(Question)
        .filter(Question.id.in_(question_ids))
        .all()
    )

    question_map = {
        question.id: question
        for question in questions
    }

    if len(question_map) != len(question_ids):
        raise HTTPException(
            status_code=400,
            detail="One or more question IDs are invalid."
        )

    results = []
    correct_count = 0

    try:
        for answer in submission.answers:
            question = question_map[answer.question_id]

            if question.topic.casefold() != submission.topic.strip().casefold():
                raise HTTPException(
                    status_code=400,
                    detail="A submitted question does not belong to the selected topic."
                )

            selected = answer.selected_answer.strip().upper()

            option_map = {
                "A": question.option_a,
                "B": question.option_b,
                "C": question.option_c,
                "D": question.option_d
            }

            # Accept either an option letter or the full option text.
            selected_text = option_map.get(
                selected,
                answer.selected_answer.strip()
            )

            is_correct = (
                selected_text.strip().casefold()
                == question.correct_answer.strip().casefold()
            )

            score = 1.0 if is_correct else 0.0

            if is_correct:
                correct_count += 1

            assessment = Assessment(
                user_id=submission.user_id,
                topic=question.topic,
                question=question.question,
                selected_answer=answer.selected_answer,
                correct_answer=question.correct_answer,
                score=score
            )

            db.add(assessment)

            results.append({
                "question_id": question.id,
                "is_correct": is_correct,
                "score": score
            })

        db.commit()

    except Exception:
        db.rollback()
        raise

    total_questions = len(submission.answers)

    return {
        "user_id": submission.user_id,
        "topic": submission.topic,
        "total_questions": total_questions,
        "correct_answers": correct_count,
        "incorrect_answers": total_questions - correct_count,
        "percentage": round(
            correct_count / total_questions * 100, 2
        ),
        "results": results
    }
