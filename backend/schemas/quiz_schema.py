
from pydantic import BaseModel, Field


class QuizRequest(BaseModel):
    topic: str
    number_of_questions: int = Field(default=3, ge=1, le=50)


class QuizAnswer(BaseModel):
    question_id: int
    selected_answer: str


class QuizSubmission(BaseModel):
    user_id: int
    topic: str
    answers: list[QuizAnswer]
