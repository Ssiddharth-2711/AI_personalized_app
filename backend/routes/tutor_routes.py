from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.schemas.tutor_schema import TutorRequest
from backend.services.performance_service import get_user_performance
from rag.ai_tutor import ask_tutor


router = APIRouter(
    prefix="/tutor",
    tags=["AI Tutor"]
)


@router.post("/ask")
def tutor_question(
    request: TutorRequest,
    db: Session = Depends(get_db)
):

    performance = get_user_performance(
        request.user_id,
        db
    )

    answer = ask_tutor(
        request.question,
        performance
    )

    return {
        "user_id": request.user_id,
        "question": request.question,
        "performance": performance,
        "answer": answer
    }