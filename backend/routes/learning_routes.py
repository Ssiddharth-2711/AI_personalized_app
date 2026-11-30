from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.recommendation_service import get_recommendations


router = APIRouter(
    prefix="/learning",
    tags=["Learning"]
)


@router.get("/{user_id}")
def personalized_learning(
    user_id: int,
    db: Session = Depends(get_db)
):

    recommendations = get_recommendations(user_id, db)

    return {
        "user_id": user_id,
        "learning_plan": recommendations
    }