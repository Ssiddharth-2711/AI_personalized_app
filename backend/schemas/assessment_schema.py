from pydantic import BaseModel


class AssessmentCreate(BaseModel):
    user_id: int
    topic: str
    question: str
    selected_answer: str
    correct_answer: str