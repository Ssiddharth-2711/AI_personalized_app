from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.assessment import Assessment
from backend.schemas.assessment_schema import AssessmentCreate


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"]
)


@router.post("/")
def create_assessment(
    assessment: AssessmentCreate,
    db: Session = Depends(get_db)
):

    if assessment.selected_answer == assessment.correct_answer:
        score = 1.0
    else:
        score = 0.0

    new_assessment = Assessment(
        user_id=assessment.user_id,
        topic=assessment.topic,
        question=assessment.question,
        selected_answer=assessment.selected_answer,
        correct_answer=assessment.correct_answer,
        score=score
    )

    db.add(new_assessment)
    db.commit()
    db.refresh(new_assessment)

    return new_assessment


@router.get("/{user_id}")
def get_user_assessments(
    user_id: int,
    db: Session = Depends(get_db)
):

    assessments = (
        db.query(Assessment)
        .filter(Assessment.user_id == user_id)
        .all()
    )

    return assessments