
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.progress_service import (
    get_progress_history,
    get_progress_summary
)
from backend.services.progress_service import (
    get_progress_history,
    get_progress_summary,
    get_overall_progress
)

router = APIRouter(
    prefix="/progress",
    tags=["Learning Progress"]
)


@router.get("/{user_id}")
def user_progress(
    user_id: int,
    db: Session = Depends(get_db)
):
    if user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="User ID must be positive."
        )

    return get_progress_history(user_id, db)


@router.get("/{user_id}/summary")
def user_progress_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    if user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="User ID must be positive."
        )

    return get_progress_summary(user_id, db)


@router.get("/{user_id}/overall")
def overall_progress(
    user_id: int,
    db: Session = Depends(get_db)
):
    if user_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="User ID must be positive."
        )

    return get_overall_progress(user_id, db)