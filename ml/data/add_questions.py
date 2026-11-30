from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.models.question import Question


DATABASE_URL = "sqlite:///./learning_platform.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

db = SessionLocal()


questions = [

    # ---------------- KNN ----------------

    {
        "topic": "KNN",
        "question": "What does KNN stand for?",
        "option_a": "K-Nearest Neighbors",
        "option_b": "K-Normal Networks",
        "option_c": "Kernel Neural Network",
        "option_d": "Known Nearest Nodes",
        "correct_answer": "K-Nearest Neighbors"
    },

    {
        "topic": "KNN",
        "question": "KNN is mainly used for which type of tasks?",
        "option_a": "Classification and regression",
        "option_b": "Database management",
        "option_c": "Image compression only",
        "option_d": "Sorting",
        "correct_answer": "Classification and regression"
    },

    {
        "topic": "KNN",
        "question": "What does the value K represent in KNN?",
        "option_a": "Number of nearest neighbors",
        "option_b": "Number of classes only",
        "option_c": "Number of features",
        "option_d": "Number of datasets",
        "correct_answer": "Number of nearest neighbors"
    },

    {
        "topic": "KNN",
        "question": "Which distance measure is commonly used in KNN?",
        "option_a": "Euclidean distance",
        "option_b": "Manhattan only",
        "option_c": "Cosine only",
        "option_d": "Hamming only",
        "correct_answer": "Euclidean distance"
    },

    {
        "topic": "KNN",
        "question": "What can happen if K is chosen too small in KNN?",
        "option_a": "The model may be sensitive to noise",
        "option_b": "The model always underfits",
        "option_c": "The dataset becomes smaller",
        "option_d": "Training data is deleted",
        "correct_answer": "The model may be sensitive to noise"
    },


    # ---------------- Decision Tree ----------------

    {
        "topic": "Decision Tree",
        "question": "What is the basic structure of a Decision Tree?",
        "option_a": "Nodes and branches",
        "option_b": "Only vectors",
        "option_c": "Only clusters",
        "option_d": "Only matrices",
        "correct_answer": "Nodes and branches"
    },

    {
        "topic": "Decision Tree",
        "question": "Which measure is commonly used to select a split in a Decision Tree?",
        "option_a": "Information Gain",
        "option_b": "Euclidean Distance",
        "option_c": "Learning Rate",
        "option_d": "Batch Size",
        "correct_answer": "Information Gain"
    },

    {
        "topic": "Decision Tree",
        "question": "What is entropy used for in a Decision Tree?",
        "option_a": "Measuring impurity",
        "option_b": "Calculating distance",
        "option_c": "Normalizing images",
        "option_d": "Reducing database size",
        "correct_answer": "Measuring impurity"
    },

    {
        "topic": "Decision Tree",
        "question": "What problem can occur when a Decision Tree becomes too deep?",
        "option_a": "Overfitting",
        "option_b": "Underfitting only",
        "option_c": "Data deletion",
        "option_d": "Database failure",
        "correct_answer": "Overfitting"
    },

    {
        "topic": "Decision Tree",
        "question": "Which algorithm uses Information Gain to build a Decision Tree?",
        "option_a": "ID3",
        "option_b": "KNN",
        "option_c": "SVM",
        "option_d": "K-Means",
        "correct_answer": "ID3"
    }
]


added = 0

for item in questions:

    question = Question(
        topic=item["topic"],
        question=item["question"],
        option_a=item["option_a"],
        option_b=item["option_b"],
        option_c=item["option_c"],
        option_d=item["option_d"],
        correct_answer=item["correct_answer"]
    )

    db.add(question)
    added += 1


db.commit()

print(f"Added {added} questions successfully.")

db.close()