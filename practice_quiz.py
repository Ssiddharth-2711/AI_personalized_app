
import streamlit as st
import requests


def render_practice_quiz(api_url, user_id):
    st.subheader("🎯 Personalized Practice Quiz")

    try:
        response = requests.get(
            f"{api_url}/recommendations/{user_id}",
            timeout=10,
        )
        response.raise_for_status()
        recommendations = response.json()

    except requests.RequestException:
        st.error("Unable to load practice questions.")
        return

    if not recommendations:
        st.info("Complete an assessment to get practice questions.")
        return

    topics = [
        item["topic"]
        for item in recommendations
        if item.get("questions")
    ]

    if not topics:
        st.info("No practice questions are available yet.")
        return

    selected_topic = st.selectbox(
        "Choose a topic",
        topics,
        key=f"quiz_topic_{user_id}",
    )

    selected_item = next(
        item for item in recommendations
        if item["topic"] == selected_topic
    )

    questions = selected_item.get("questions", [])

    if not questions:
        st.info("No questions available for this topic.")
        return

    quiz_key = f"quiz_answers_{user_id}_{selected_topic}"
    result_key = f"quiz_result_{user_id}_{selected_topic}"

    if quiz_key not in st.session_state:
        st.session_state[quiz_key] = {}

    with st.form(f"quiz_form_{user_id}_{selected_topic}"):
        for question in questions:
            question_id = question["id"]

            options = {
                "A": question.get("option_a", ""),
                "B": question.get("option_b", ""),
                "C": question.get("option_c", ""),
                "D": question.get("option_d", ""),
            }

            st.write(
                f"**Q. {question['question']}**"
            )

            st.radio(
                "Select your answer",
                options=list(options.keys()),
                format_func=lambda key, opts=options: (
                    f"{key}. {opts[key]}"
                ),
                key=f"{quiz_key}_{question_id}",
            )

        submitted = st.form_submit_button("Submit Quiz")

    if submitted:
        answers = {}

        for question in questions:
            question_id = question["id"]
            answer = st.session_state.get(
                f"{quiz_key}_{question_id}"
            )

            if answer:
                answers[question_id] = answer

        if len(answers) != len(questions):
            st.warning("Please answer every question before submitting.")
            return

        # The recommendation API does not expose correct answers.
        # We must use the assessment backend to grade answers safely.
        st.session_state[result_key] = {
            "answers": answers,
            "questions": questions,
        }

        st.info(
            "Your answers are ready. Next, connect this quiz to a "
            "backend grading endpoint so scores are calculated securely."
        )
