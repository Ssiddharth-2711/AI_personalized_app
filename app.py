
import streamlit as st
import requests
import pandas as pd
from study_plan import render_study_plan
from practice_quiz import render_practice_quiz

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Personalized Learning",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Personalized Learning Dashboard")
st.write("Track your learning performance and discover what to study next.")

user_id = st.number_input(
    "User ID",
    min_value=1,
    value=1,
    step=1
)

# --------------------------------------------------
# DASHBOARD CONTROLS
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:
    load_progress = st.button(
        "Load My Progress",
        type="primary"
    )

with col2:
    refresh_dashboard = st.button("🔄 Refresh Dashboard")

if load_progress or refresh_dashboard:
    st.session_state["show_progress"] = True

if st.session_state.get("show_progress", False):
    try:
        overall_response = requests.get(
            f"{API_URL}/progress/{int(user_id)}/overall",
            timeout=15
        )

        summary_response = requests.get(
            f"{API_URL}/progress/{int(user_id)}/summary",
            timeout=15
        )

        recommendation_response = requests.get(
            f"{API_URL}/recommendations/{int(user_id)}",
            timeout=30
        )

        overall_response.raise_for_status()
        summary_response.raise_for_status()
        recommendation_response.raise_for_status()

        overall = overall_response.json()
        summary = summary_response.json()
        recommendations = recommendation_response.json()

        st.subheader("📊 Overall Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Attempts",
            overall["total_attempts"]
        )

        col2.metric(
            "Correct Answers",
            overall["correct_answers"]
        )

        col3.metric(
            "Wrong Answers",
            overall["wrong_answers"]
        )

        col4.metric(
            "Overall Accuracy",
            f'{overall["accuracy"]}%'
        )

        st.divider()
        st.subheader("📚 Topic-wise Progress")

        topics = summary.get("topics", [])

        if topics:
            df = pd.DataFrame(topics)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            chart_data = df.set_index("topic")["accuracy"]
            st.bar_chart(chart_data)

            weak_topics = [
                topic for topic in topics
                if topic.get("level") == "Weak"
            ]

            st.subheader("Topics Needing Attention")

            if weak_topics:
                for topic in weak_topics:
                    st.warning(
                        f'{topic["topic"]}: '
                        f'{topic["accuracy"]}% accuracy'
                    )
            else:
                st.success("No weak topics identified!")

        else:
            st.info("No topic progress found yet.")

        st.divider()
        st.subheader("🤖 Personalized Recommendations")

        if recommendations:
            for item in recommendations:
                with st.expander(
                    f'{item["topic"]} — {item["priority"]} Priority'
                ):
                    st.write(
                        f'**Accuracy:** {item["accuracy"]}%'
                    )
                    st.write(item["recommendation"])
                    st.write(
                        "**Practice questions available:**",
                        len(item.get("questions", []))
                    )
        else:
            st.info("No recommendations available.")

    except requests.RequestException as error:
        st.error(
            "Could not connect to the FastAPI backend. "
            "Make sure your API server is running."
        )
        st.caption(str(error))

    except (KeyError, ValueError, TypeError) as error:
        st.error(f"Unexpected API response: {error}")


# --------------------------------------------------
# PERSONALIZED STUDY MODE
# --------------------------------------------------

st.divider()
st.header("📖 Personalized Study Mode")

if st.button("Start My Study Session"):
    try:
        response = requests.get(
            f"{API_URL}/study/{int(user_id)}",
            timeout=120
        )
        response.raise_for_status()

        study_data = response.json()

        st.session_state["study_data"] = study_data
        st.session_state["study_user_id"] = int(user_id)

        # Clear previous quiz results for the new session.
        st.session_state.pop("study_results", None)

    except requests.RequestException as error:
        st.error("Could not load the study session.")
        st.caption(str(error))

study_data = st.session_state.get("study_data")

if (
    study_data
    and st.session_state.get("study_user_id") == int(user_id)
):
    st.subheader(
        f'📚 Recommended Topic: {study_data["recommended_topic"]}'
    )

    st.write(
        f'Accuracy: {study_data["accuracy"]}% '
        f'| Priority: {study_data["priority"]}'
    )

    st.markdown("### AI Tutor Explanation")
    st.markdown(study_data["explanation"])

    quiz = study_data["practice_quiz"]
    questions = quiz["questions"]

    st.markdown("### 📝 Practice Quiz")

    answers = {}

    with st.form(f'study_quiz_form_{quiz["quiz_id"]}'):
        for question in questions:
            index = question["question_index"]

            answers[index] = st.radio(
                question["question"],
                question["options"],
                key=f'study_{quiz["quiz_id"]}_{index}',
                index=None
            )

        submitted = st.form_submit_button("Submit Quiz")

    if submitted:
        unanswered = [
            index
            for index, answer in answers.items()
            if answer is None
        ]

        if unanswered:
            st.warning("Please answer every question first.")

        else:
            results = []
            errors = []

            with st.spinner("Submitting your quiz..."):
                for question in questions:
                    index = question["question_index"]

                    try:
                        result_response = requests.post(
                            f"{API_URL}/ai-questions/submit",
                            json={
                                "user_id": int(user_id),
                                "quiz_id": quiz["quiz_id"],
                                "question_index": index,
                                "selected_answer": answers[index]
                            },
                            timeout=30
                        )

                        result_response.raise_for_status()
                        results.append(result_response.json())

                    except requests.RequestException as error:
                        errors.append(str(error))
                        break

            if errors:
                st.error(
                    "Quiz submission was not completed successfully. "
                    "Some answers may already have been saved. "
                    "Check the API and progress before retrying, "
                    "to avoid duplicate attempts."
                )
                st.caption(errors[0])

            else:
                correct = sum(
                    1
                    for result in results
                    if result.get("result") == "Correct"
                )

                st.session_state["study_results"] = {
                    "quiz_id": quiz["quiz_id"],
                    "results": results,
                    "correct": correct,
                    "total": len(results)
                }

                # Keep the dashboard visible after rerunning.
                st.session_state["show_progress"] = True

                # Automatically reload progress and recommendations.
                st.rerun()

    study_results = st.session_state.get("study_results")

    if (
        study_results
        and study_results["quiz_id"] == quiz["quiz_id"]
    ):
        st.success(
            f'Your score: {study_results["correct"]}/'
            f'{study_results["total"]}'
        )

        for index, result in enumerate(study_results["results"]):
            st.write(
                f'**Question {index + 1}: {result["result"]}**'
            )
            st.write(
                f'Correct answer: {result["correct_answer"]}'
            )
            st.write(result["explanation"])





# --------------------------------------------------
# VISUAL LEARNING ANALYTICS
# --------------------------------------------------

st.divider()
st.header("📈 Visual Learning Analytics")

if st.button("Analyze My Learning"):
    try:
        response = requests.get(
            f"{API_URL}/progress/{int(user_id)}",
            timeout=30
        )
        response.raise_for_status()

        history = response.json()

        if not history:
            st.info(
                "Complete some assessments to analyze your performance."
            )
        else:
            df_history = pd.DataFrame(history)

            required_columns = {
                "assessment_id",
                "topic",
                "accuracy",
                "total_attempts",
                "correct_answers"
            }

            missing_columns = required_columns - set(df_history.columns)

            if missing_columns:
                st.error(
                    f"Progress API is missing columns: "
                    f"{', '.join(sorted(missing_columns))}"
                )

            else:
                df_history["accuracy"] = pd.to_numeric(
                    df_history["accuracy"],
                    errors="coerce"
                )

                df_history = df_history.dropna(
                    subset=["assessment_id", "topic", "accuracy"]
                )

                df_history = df_history.sort_values("assessment_id")

                # ------------------------------------------
                # TOPIC-WISE IMPROVEMENT ANALYSIS
                # ------------------------------------------

                st.subheader("🎯 Topic Improvement Analysis")

                topic_results = []

                for topic, group in df_history.groupby("topic"):
                    group = group.sort_values("assessment_id")

                    first_accuracy = float(
                        group.iloc[0]["accuracy"]
                    )
                    latest_accuracy = float(
                        group.iloc[-1]["accuracy"]
                    )

                    change = latest_accuracy - first_accuracy

                    if len(group) < 2:
                        status = "Not enough data"
                    elif change > 0.5:
                        status = "Improving"
                    elif change < -0.5:
                        status = "Declining"
                    else:
                        status = "Stable"

                    latest = group.iloc[-1]

                    topic_results.append({
                        "Topic": topic,
                        "First Accuracy (%)": round(
                            first_accuracy, 2
                        ),
                        "Latest Accuracy (%)": round(
                            latest_accuracy, 2
                        ),
                        "Change (percentage points)": round(
                            change, 2
                        ),
                        "Status": status,
                        "Total Attempts": int(
                            latest["total_attempts"]
                        ),
                        "Correct Answers": int(
                            latest["correct_answers"]
                        )
                    })

                analysis_df = pd.DataFrame(topic_results)

                if analysis_df.empty:
                    st.info("No valid topic data is available.")

                else:
                    improving = int(
                        (analysis_df["Status"] == "Improving").sum()
                    )
                    declining = int(
                        (analysis_df["Status"] == "Declining").sum()
                    )
                    stable = int(
                        (analysis_df["Status"] == "Stable").sum()
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Improving Topics", improving)
                    col2.metric("Declining Topics", declining)
                    col3.metric("Stable Topics", stable)

                    st.dataframe(
                        analysis_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    # --------------------------------------
                    # LATEST ACCURACY COMPARISON
                    # --------------------------------------

                    st.subheader("📊 Latest Accuracy by Topic")

                    latest_chart = (
                        analysis_df[
                            ["Topic", "Latest Accuracy (%)"]
                        ]
                        .set_index("Topic")
                        .sort_values("Latest Accuracy (%)")
                    )

                    st.bar_chart(latest_chart)

                    # --------------------------------------
                    # ACCURACY TREND
                    # --------------------------------------

                    st.subheader("📈 Accuracy Trend Over Assessments")

                    topics = sorted(
                        df_history["topic"].unique().tolist()
                    )

                    selected_topics = st.multiselect(
                        "Choose topics to compare",
                        options=topics,
                        default=topics,
                        key=f"analytics_topics_{int(user_id)}"
                    )

                    filtered = df_history[
                        df_history["topic"].isin(selected_topics)
                    ].copy()

                    if filtered.empty:
                        st.info("Select at least one topic.")

                    else:
                        filtered["Assessment Number"] = (
                            filtered.groupby("topic").cumcount() + 1
                        )

                        chart_data = filtered.pivot(
                            index="Assessment Number",
                            columns="topic",
                            values="accuracy"
                        )

                        st.line_chart(
                            chart_data,
                            y_label="Accuracy (%)"
                        )

                        st.caption(
                            "Assessment order is based on assessment ID. "
                            "The chart uses the cumulative accuracy values "
                            "returned by your existing progress API."
                        )

                    # --------------------------------------
                    # STUDY PRIORITY SUGGESTIONS
                    # --------------------------------------

                    st.subheader("📚 Suggested Study Priorities")

                    needs_attention = analysis_df[
                        analysis_df["Latest Accuracy (%)"] < 70
                    ].sort_values("Latest Accuracy (%)")

                    if not needs_attention.empty:
                        for _, row in needs_attention.iterrows():
                            st.warning(
                                f'**{row["Topic"]}** — '
                                f'{row["Latest Accuracy (%)"]}% accuracy. '
                                f'Suggested action: revise this topic '
                                f'and practice more questions.'
                            )
                    else:
                        st.success(
                            "All recorded topics have at least 70% "
                            "accuracy. Keep practicing to maintain "
                            "your progress!"
                        )

    except requests.RequestException as error:
        st.error("Could not load learning history.")
        st.caption(str(error))

    except (KeyError, ValueError, TypeError) as error:
        st.error(f"Unexpected progress response: {error}")

# --------------------------------------------------
# PERSONALIZED 7-DAY STUDY PLAN
# --------------------------------------------------

render_study_plan(API_URL, int(user_id))
render_practice_quiz(API_URL, user_id)