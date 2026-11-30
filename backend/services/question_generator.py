
import json
import os

from dotenv import load_dotenv
from groq import Groq

from rag.retriever import retrieve_context


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError(
        "GROQ_API_KEY is missing. Check your .env file."
    )

client = Groq(api_key=api_key)


def generate_practice_questions(
    topic: str,
    number_of_questions: int = 5
):
    topic = topic.strip()

    if not topic:
        raise ValueError("Topic cannot be empty.")

    number_of_questions = max(
        1,
        min(number_of_questions, 10)
    )

    # Retrieve learning material from RAG
    context_documents = retrieve_context(
        topic,
        top_k=3
    )

    if not context_documents:
        return {
            "topic": topic,
            "questions": [],
            "message": (
                "No relevant learning material was found "
                "for this topic."
            )
        }

    context = "\n\n".join(
        str(document) for document in context_documents
    )

    system_prompt = """
You are an educational quiz generator.

Use only the supplied learning material.
Create multiple-choice questions suitable for a student.

Return valid JSON only, with this structure:
{
  "questions": [
    {
      "question": "Question text",
      "option_a": "Option A",
      "option_b": "Option B",
      "option_c": "Option C",
      "option_d": "Option D",
      "correct_answer": "Exact text of the correct option",
      "explanation": "Brief explanation based on the material"
    }
  ]
}

Rules:
- Every question must be answerable from the supplied material.
- Provide exactly four options.
- Only one option should be correct.
- The correct_answer must match one option exactly.
- Avoid duplicate questions.
- Do not add facts absent from the material.
- Return JSON only, without Markdown fences.
"""

    user_prompt = f"""
Topic: {topic}
Number of questions: {number_of_questions}

Learning material:
{context}

Generate the requested questions using this material.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3,
        max_completion_tokens=2000
    )

    content = response.choices[0].message.content

    try:
        result = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        raise RuntimeError(
            "The AI returned invalid JSON. Please try again."
        )

    questions = result.get("questions", [])

    if not isinstance(questions, list):
        raise RuntimeError(
            "The AI response did not contain a valid question list."
        )

    validated_questions = []

    for question in questions:
        if not isinstance(question, dict):
            continue

        required_fields = [
            "question",
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "correct_answer",
            "explanation"
        ]

        if not all(
            isinstance(question.get(field), str)
            and question[field].strip()
            for field in required_fields
        ):
            continue

        options = [
            question["option_a"],
            question["option_b"],
            question["option_c"],
            question["option_d"]
        ]

        if question["correct_answer"] not in options:
            continue

        validated_questions.append(question)

    return {
        "topic": topic,
        "total_questions": len(validated_questions),
        "questions": validated_questions
    }