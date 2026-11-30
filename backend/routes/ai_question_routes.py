
import uuid

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.models.assessment import Assessment
from backend.services.question_generator import (
    generate_practice_questions
)

router = APIRouter(prefix="/ai-questions", tags=["AI Questions"])

# Temporary storage for active quizzes
quiz_store = {}


class AIQuestionRequest(BaseModel):
    user_id: int = Field(gt=0)
    topic: str = Field(min_length=1, max_length=100)
    number_of_questions: int = Field(default=5, ge=1, le=10)


class AIAnswerRequest(BaseModel):
    user_id: int = Field(gt=0)
    quiz_id: str = Field(min_length=1)
    question_index: int = Field(ge=0)
    selected_answer: str = Field(min_length=1)


def get_options(question):
    """Support both list-based and option_a/option_b formats."""
    if isinstance(question.get("options"), list):
        return question["options"]

    if isinstance(question.get("options"), dict):
        return list(question["options"].values())

    option_keys = ["option_a", "option_b", "option_c", "option_d"]

    if all(key in question for key in option_keys):
        return [question[key] for key in option_keys]

    raise ValueError(
        "Generated question has no valid options structure."
    )


@router.post("/generate")
def generate_ai_questions(request: AIQuestionRequest):
    try:
        result = generate_practice_questions(
            topic=request.topic,
            number_of_questions=request.number_of_questions
        )

        if not isinstance(result, dict):
            raise ValueError("Question generator returned invalid data.")

        generated_questions = result.get("questions", [])

        if not generated_questions:
            raise ValueError("No questions were generated.")

        normalized_questions = []

        for question in generated_questions:
            options = get_options(question)

            if len(options) != 4:
                raise ValueError(
                    "Each generated question must have four options."
                )

            if not all(isinstance(option, str) for option in options):
                raise ValueError("Question options must be text.")

            correct_answer = question.get("correct_answer")

            if not isinstance(correct_answer, str):
                raise ValueError(
                    "Generated question has no valid correct answer."
                )

            matching_options = [
                option for option in options
                if option.strip().casefold()
                == correct_answer.strip().casefold()
            ]

            if not matching_options:
                raise ValueError(
                    "Correct answer does not match any option."
                )

            normalized_questions.append({
                "question": question["question"],
                "options": options,
                "correct_answer": matching_options[0],
                "explanation": question.get("explanation", "")
            })

        quiz_id = uuid.uuid4().hex

        quiz_store[quiz_id] = {
            "user_id": request.user_id,
            "topic": result.get("topic", request.topic),
            "questions": normalized_questions
        }

        # Do not expose correct answers before submission.
        public_questions = [
            {
                "question_index": index,
                "question": question["question"],
                "options": question["options"]
            }
            for index, question in enumerate(normalized_questions)
        ]

        return {
            "quiz_id": quiz_id,
            "topic": quiz_store[quiz_id]["topic"],
            "total_questions": len(public_questions),
            "questions": public_questions
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error
    except Exception as error:
        print("AI QUESTION GENERATION ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not generate questions. Check the server terminal."
        ) from error


@router.post("/submit")
def submit_ai_answer(
    answer: AIAnswerRequest,
    db: Session = Depends(get_db)
):
    quiz = quiz_store.get(answer.quiz_id)

    if quiz is None:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found. Generate a new quiz."
        )

    if quiz["user_id"] != answer.user_id:
        raise HTTPException(
            status_code=403,
            detail="This quiz belongs to a different user."
        )

    questions = quiz["questions"]

    if answer.question_index >= len(questions):
        raise HTTPException(
            status_code=400,
            detail="Invalid question index."
        )

    question = questions[answer.question_index]
    options = question["options"]
    selected = answer.selected_answer.strip()

    # Accept A/B/C/D or the complete option text.
    letters = ["A", "B", "C", "D"]

    if selected.upper() in letters:
        selected_text = options[letters.index(selected.upper())]
    else:
        selected_text = next(
            (
                option for option in options
                if option.strip().casefold() == selected.casefold()
            ),
            None
        )

    if selected_text is None:
        raise HTTPException(
            status_code=400,
            detail="Choose A, B, C, D, or enter a valid option."
        )

    correct_answer = question["correct_answer"]
    is_correct = (
        selected_text.strip().casefold()
        == correct_answer.strip().casefold()
    )

    assessment = Assessment(
        user_id=answer.user_id,
        topic=quiz["topic"],
        question=question["question"],
        selected_answer=selected_text,
        correct_answer=correct_answer,
        score=1.0 if is_correct else 0.0
    )

    try:
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
    except Exception as error:
        db.rollback()
        print("AI ANSWER SAVE ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Could not save the answer."
        ) from error

    return {
        "result": "Correct" if is_correct else "Wrong",
        "correct_answer": correct_answer,
        "explanation": question["explanation"],
        "score": 1.0 if is_correct else 0.0,
        "assessment_id": assessment.id
    }