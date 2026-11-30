
from ml.recommender import recommend_topics

sample_performance = [
    {"topic": "Python", "accuracy": 80},
    {"topic": "Machine Learning", "accuracy": 30},
    {"topic": "SQL", "accuracy": 60}
]

results = recommend_topics(sample_performance)

for item in results:
    print(
        f"{item['topic']}: "
        f"{item['accuracy']}% accuracy, "
        f"priority score {item['priority_score']}"
    )