
def recommend_topics(performance_data):
    """
    Rank learner topics from weakest to strongest.

    Each item must contain:
    topic, accuracy, total_questions, correct_answers.
    """

    recommendations = []

    for item in performance_data:
        accuracy = float(item["accuracy"])
        total_questions = int(item["total_questions"])
        correct_answers = int(item["correct_answers"])

        wrong_answers = total_questions - correct_answers

        recommendations.append({
            "topic": item["topic"],
            "accuracy": accuracy,
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "wrong_answers": wrong_answers,
            "priority_score": round(100 - accuracy, 2)
        })

    recommendations.sort(
        key=lambda item: item["priority_score"],
        reverse=True
    )

    return recommendations
