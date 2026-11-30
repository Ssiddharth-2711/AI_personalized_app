from rag.retriever import retrieve_context


def generate_quiz(topic: str, number_of_questions: int = 3):

    documents = retrieve_context(
        topic,
        top_k=3
    )

    context = " ".join(documents)

    quiz = []

    # Question 1
    if "hyperplane" in context.lower():

        quiz.append({
            "question": "What is the main goal of SVM?",
            "option_a": "Find the best hyperplane",
            "option_b": "Create a database",
            "option_c": "Sort the data",
            "option_d": "Remove all features",
            "correct_answer": "Find the best hyperplane"
        })

    # Question 2
    if "support vectors" in context.lower():

        quiz.append({
            "question": "What are the closest data points to the decision boundary called?",
            "option_a": "Centroids",
            "option_b": "Support vectors",
            "option_c": "Clusters",
            "option_d": "Features",
            "correct_answer": "Support vectors"
        })

    # Question 3
    if "kernel" in context.lower():

        quiz.append({
            "question": "Which technique allows SVM to handle non-linear data?",
            "option_a": "Decision Tree",
            "option_b": "Kernel",
            "option_c": "K-Means",
            "option_d": "Linear Regression",
            "correct_answer": "Kernel"
        })

    return quiz[:number_of_questions]


if __name__ == "__main__":

    quiz = generate_quiz(
        topic="SVM",
        number_of_questions=3
    )

    print("\nGenerated Quiz:\n")

    for i, question in enumerate(
        quiz,
        start=1
    ):

        print(f"\n--- Question {i} ---")

        print(
            "Question:",
            question["question"]
        )

        print(
            "A:",
            question["option_a"]
        )

        print(
            "B:",
            question["option_b"]
        )

        print(
            "C:",
            question["option_c"]
        )

        print(
            "D:",
            question["option_d"]
        )

        print(
            "Answer:",
            question["correct_answer"]
        )