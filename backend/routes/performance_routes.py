from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.performance_service import get_user_performance


router = APIRouter(
    prefix="/performance",
    tags=["Performance"]
)


@router.get("/{user_id}")
def user_performance(
    user_id: int,
    db: Session = Depends(get_db)
):

    return get_user_performance(user_id, db)