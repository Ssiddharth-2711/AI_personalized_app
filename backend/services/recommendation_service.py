
from sqlalchemy.orm import Session

from ml.recommender import recommend_topics
from ml.recommendation_predictor import predict_learning_level

from backend.models.question import Question
from backend.services.performance_service import get_user_performance


def get_recommendations(user_id: int, db: Session):

    # Step 1: Get learner performance
    performance = get_user_performance(user_id, db)

    recommendations = []

    # Step 2: Process each topic
    for topic in performance:

        accuracy = topic["accuracy"]
        total_questions = topic["total_questions"]
        correct_answers = topic["correct_answers"]

        wrong_answers = total_questions - correct_answers

        # Step 3: Predict learning level using the trained ML model
        level = predict_learning_level(
            accuracy=accuracy,
            total_questions=total_questions,
            correct_answers=correct_answers,
            wrong_answers=wrong_answers
        )

        # Step 4: Calculate priority from accuracy
        if accuracy < 40:
            priority = "High"
        elif accuracy < 70:
            priority = "Medium"
        else:
            priority = "Low"

        # Step 5: Personalize the learning activity
        normalized_level = str(level).strip().casefold()

        if normalized_level == "weak":
            action = (
                f"Study {topic['topic']} from basics, "
                "review a simple explanation, and practice "
                "beginner questions."
            )

        elif normalized_level == "average":
            action = (
                f"Revise important concepts in {topic['topic']} "
                "and practice intermediate questions."
            )

        else:
            action = (
                f"Practice advanced questions in {topic['topic']} "
                "and move to more challenging concepts."
            )

        # Step 6: Get practice questions for this topic
        questions = (
            db.query(Question)
            .filter(Question.topic == topic["topic"])
            .all()
        )

        question_list = []

        for question in questions:
            question_list.append({
                "id": question.id,
                "question": question.question,
                "option_a": question.option_a,
                "option_b": question.option_b,
                "option_c": question.option_c,
                "option_d": question.option_d
            })

        # Step 7: Store the complete recommendation
        recommendations.append({
            "topic": topic["topic"],
            "accuracy": accuracy,
            "level": level,
            "priority": priority,
            "recommendation": action,
            "questions": question_list
        })

    # Step 8: Rank topics from weakest to strongest
    ranked_topics = recommend_topics([
        {
            "topic": item["topic"],
            "accuracy": item["accuracy"],
            "total_questions": item["total_questions"],
            "correct_answers": item["correct_answers"]
        }
        for item in performance
    ])

    # Step 9: Match rankings to complete recommendations
    recommendation_map = {
        item["topic"]: item
        for item in recommendations
    }

    # Step 10: Return recommendations in ranked order
    return [
        recommendation_map[item["topic"]]
        for item in ranked_topics
        if item["topic"] in recommendation_map
    ]
