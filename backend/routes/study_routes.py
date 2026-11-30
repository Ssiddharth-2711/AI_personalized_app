
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.performance_service import get_user_performance
from backend.services.recommendation_service import get_recommendations
from backend.routes.ai_question_routes import (
    AIQuestionRequest,
    generate_ai_questions,
)
from rag.ai_tutor import ask_tutor

router = APIRouter(
    prefix="/study",
    tags=["Personalized Study"]
)


@router.get("/{user_id}")
def personalized_study(
    user_id: int,
    db: Session = Depends(get_db)
):
    if user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="User ID must be positive."
        )

    # Step 1: Get learner performance
    performance = get_user_performance(user_id, db)

    if not performance:
        raise HTTPException(
            status_code=404,
            detail="No performance data found for this user."
        )

    # Step 2: Get topic recommendations
    recommendations = get_recommendations(user_id, db)

    if not recommendations:
        raise HTTPException(
            status_code=404,
            detail="No recommendations found for this user."
        )

    # Step 3: Select the topic with the lowest accuracy
    recommendation = min(
        recommendations,
        key=lambda item: item["accuracy"]
    )

    topic = recommendation["topic"]

    # Step 4: Generate a personalized explanation
    explanation = ask_tutor(
        f"Explain {topic} in simple terms, step by step. "
        "Give an example and summarize the key concepts.",
        performance
    )

    # Step 5: Create a quiz using the existing quiz system
    # The quiz is stored server-side, and answers remain hidden.
    try:
        practice_quiz = generate_ai_questions(
            AIQuestionRequest(
                user_id=user_id,
                topic=topic,
                number_of_questions=3
            )
        )
    except HTTPException:
        raise
    except Exception as error:
        print("PERSONALIZED STUDY ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not create the personalized practice quiz."
        ) from error

    # Step 6: Return the personalized study plan
    return {
        "user_id": user_id,
        "recommended_topic": topic,
        "accuracy": recommendation["accuracy"],
        "priority": recommendation["priority"],
        "recommendation": recommendation["recommendation"],
        "explanation": explanation,
        "practice_quiz": practice_quiz
    }
