from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.recommendation_service import get_recommendations


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


@router.get("/{user_id}")
def user_recommendations(
    user_id: int,
    db: Session = Depends(get_db)
):

    return get_recommendations(user_id, db)