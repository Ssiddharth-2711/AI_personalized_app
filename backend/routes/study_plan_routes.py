
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.study_plan import StudyPlanTask
from backend.study_streak import calculate_streak



router = APIRouter(
    prefix="/study-plan",
    tags=["Personalized Study Plan"]
)


# Request model for creating a task.
class StudyPlanTaskCreate(BaseModel):
    day_number: int = Field(ge=1, le=7)
    topic: str = Field(min_length=1, max_length=200)
    task_title: str = Field(min_length=1, max_length=200)
    duration_minutes: int = Field(gt=0, le=60)


# Request model for generating a plan.
class StudyPlanCreate(BaseModel):
    tasks: list[StudyPlanTaskCreate] = Field(
        min_length=1,
        max_length=28
    )
    replace_existing: bool = False


# Request model for updating completion status.
class TaskCompletionUpdate(BaseModel):
    is_completed: bool


def task_to_dict(task: StudyPlanTask):
    return {
        "id": task.id,
        "user_id": task.user_id,
        "day_number": task.day_number,
        "topic": task.topic,
        "task_title": task.task_title,
        "duration_minutes": task.duration_minutes,
        "is_completed": task.is_completed,
        "created_at": task.created_at,
        "completed_at": task.completed_at
    }


@router.post("/{user_id}/generate")
def generate_study_plan(
    user_id: int,
    plan: StudyPlanCreate,
    db: Session = Depends(get_db)
):
    """
    Save a seven-day study plan.

    If a plan already exists for this user, return it instead
    of creating duplicate tasks.
    """

    existing_tasks = (
        db.query(StudyPlanTask)
        .filter(StudyPlanTask.user_id == user_id)
        .order_by(
            StudyPlanTask.day_number,
            StudyPlanTask.id
        )
        .all()
    )

    if existing_tasks and not plan.replace_existing:
        return {
        "message": "An existing study plan was returned. Set replace_existing to true to regenerate it.",
        "tasks": [
            task_to_dict(task) for task in existing_tasks
        ]
    }

    # Validate that each day has tasks totalling 60 minutes.
    daily_totals = {}

    for task in plan.tasks:
        daily_totals[task.day_number] = (
            daily_totals.get(task.day_number, 0)
            + task.duration_minutes
        )

    if set(daily_totals) != set(range(1, 8)):
        raise HTTPException(
            status_code=400,
            detail="The plan must contain tasks for all seven days."
        )

    if any(total != 60 for total in daily_totals.values()):
        raise HTTPException(
            status_code=400,
            detail="Each day must contain exactly 60 minutes of tasks."
        )

    try:
        if existing_tasks:
            for old_task in existing_tasks:
                db.delete(old_task)
        saved_tasks = []

        for task_data in plan.tasks:
            task = StudyPlanTask(
                user_id=user_id,
                day_number=task_data.day_number,
                topic=task_data.topic,
                task_title=task_data.task_title,
                duration_minutes=task_data.duration_minutes,
                is_completed=False
            )

            db.add(task)
            saved_tasks.append(task)

        db.commit()

        for task in saved_tasks:
            db.refresh(task)

        return {
            "message": "Study plan saved successfully.",
            "tasks": [
                task_to_dict(task) for task in saved_tasks
            ]
        }

    except Exception:
        db.rollback()
        raise


@router.get("/{user_id}")
def get_study_plan(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve the saved plan and its completion progress."""

    tasks = (
        db.query(StudyPlanTask)
        .filter(StudyPlanTask.user_id == user_id)
        .order_by(
            StudyPlanTask.day_number,
            StudyPlanTask.id
        )
        .all()
    )

    completed = sum(1 for task in tasks if task.is_completed)
    total = len(tasks)

    return {
        "user_id": user_id,
        "total_tasks": total,
        "completed_tasks": completed,
        "completion_percentage": (
            round(completed / total * 100, 2) if total else 0
        ),
        "tasks": [task_to_dict(task) for task in tasks]
    }


@router.patch("/{user_id}/tasks/{task_id}")
def update_task_completion(
    user_id: int,
    task_id: int,
    update: TaskCompletionUpdate,
    db: Session = Depends(get_db)
):
    """Mark one of the user's tasks complete or incomplete."""

    task = (
        db.query(StudyPlanTask)
        .filter(
            StudyPlanTask.id == task_id,
            StudyPlanTask.user_id == user_id
        )
        .first()
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Study-plan task not found for this user."
        )

    task.is_completed = update.is_completed
    task.completed_at = (
        datetime.now(timezone.utc)
        if update.is_completed
        else None
    )

    db.commit()
    db.refresh(task)

    return {
        "message": "Task completion updated.",
        "task": task_to_dict(task)
    }


@router.get("/{user_id}/streak")
def get_study_streak(user_id: int, db: Session = Depends(get_db)):
    tasks = (
        db.query(StudyPlanTask)
        .filter(
            StudyPlanTask.user_id == user_id,
            StudyPlanTask.is_completed == True,
        )
        .all()
    )

    timestamps = [
        task.completed_at
        for task in tasks
        if task.completed_at is not None
    ]

    return calculate_streak(timestamps)
