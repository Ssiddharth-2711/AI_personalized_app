
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from backend.database.database import Base


class StudyPlanTask(Base):
    __tablename__ = "study_plan_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    day_number = Column(Integer, nullable=False)
    topic = Column(String, nullable=False)
    task_title = Column(String, nullable=False)
    duration_minutes = Column(Integer, nullable=False)

    is_completed = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)
