from pydantic import BaseModel


class TutorRequest(BaseModel):
    user_id: int
    question: str