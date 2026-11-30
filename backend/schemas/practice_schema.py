from pydantic import BaseModel


class PracticeAnswer(BaseModel):
    user_id: int
    question_id: int
    selected_answer: str