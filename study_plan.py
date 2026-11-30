
import requests
import streamlit as st

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date
def render_study_plan(api_url: str, user_id: int):
    st.divider()
    st.header("🗓️ My Personalized 7-Day Study Plan")

    plan_url = f"{api_url}/study-plan/{user_id}"

    
    # Personalized learning recommendations
    st.subheader("🎯 Personalized Learning Recommendations")

    try:
        response = requests.get(
            f"{api_url}/recommendations/{user_id}",
            timeout=10,
        )
        response.raise_for_status()
        recommendations = response.json()

        if recommendations:
            # Weakest topic first
            recommendations = sorted(
                recommendations,
                key=lambda item: item.get("accuracy", 0),
            )

            for item in recommendations:
                topic = item.get("topic", "Unknown Topic")
                accuracy = float(item.get("accuracy", 0))
                level = item.get("level", "Unknown")
                priority = item.get("priority", "Normal")
                advice = item.get(
                    "recommendation",
                    "Continue studying and practicing.",
                )

                with st.container(border=True):
                    st.subheader(f"📚 {topic}")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("Accuracy", f"{accuracy:.2f}%")
                    col2.metric("Level", level)
                    col3.metric("Priority", priority)

                    st.progress(
                        max(0.0, min(accuracy / 100, 1.0))
                    )

                    st.write("**Recommended Action**")
                    st.write(advice)

                    questions = item.get("questions", [])

                    if questions:
                        with st.expander(
                            f"Practice {topic} ({len(questions)} questions)"
                        ):
                            for index, question in enumerate(
                                questions, start=1
                            ):
                                st.write(
                                    f"**Q{index}.** "
                                    f"{question.get('question', 'Question unavailable')}"
                                )

                                options = [
                                    question.get("option_a", ""),
                                    question.get("option_b", ""),
                                    question.get("option_c", ""),
                                    question.get("option_d", ""),
                                ]

                                for option_index, option in enumerate(
                                    options
                                ):
                                    if option:
                                        st.write(
                                            f"{chr(65 + option_index)}. {option}"
                                        )
        else:
            st.info(
                "No recommendations available yet. "
                "Complete an assessment to get personalized advice."
            )

    except requests.RequestException as error:
        st.warning(
            f"Unable to load recommendations: {error}"
        )


    # Refreshing reloads the plan; it does not delete saved progress.
    study_date = Column(Date, nullable=True)
    if st.button("Generate / Refresh My Study Plan"):
        st.rerun()

    # 1. Load the saved study plan.
    try:
        response = requests.get(plan_url, timeout=10)
        response.raise_for_status()
        plan_data = response.json()
    except requests.RequestException as exc:
        st.error(f"Could not load your saved study plan: {exc}")
        return

    tasks = plan_data.get("tasks", [])

    # 2. Generate a plan if no saved plan exists.
    if not tasks:
        try:
            summary_response = requests.get(
                f"{api_url}/progress/{user_id}/summary",
                timeout=10,
            )
            summary_response.raise_for_status()
            summary = summary_response.json()

            recommendations_response = requests.get(
                f"{api_url}/recommendations/{user_id}",
                timeout=10,
            )
            recommendations_response.raise_for_status()
            recommendations = recommendations_response.json()

            history_response = requests.get(
                f"{api_url}/progress/{user_id}",
                timeout=10,
            )
            history_response.raise_for_status()
            history = history_response.json()

        except requests.RequestException as exc:
            st.error(f"Could not load your learning data: {exc}")
            return

        # Extract topic names and their accuracy values.
        topic_accuracy = {}

        def collect_topics(data):
            if isinstance(data, dict):
                topic = data.get("topic") or data.get("topic_name")
                accuracy = data.get("accuracy")

                if (
                    topic
                    and isinstance(accuracy, (int, float))
                    and not isinstance(accuracy, bool)
                ):
                    topic_accuracy[str(topic)] = float(accuracy)

                for value in data.values():
                    collect_topics(value)

            elif isinstance(data, list):
                for item in data:
                    collect_topics(item)

        collect_topics(summary)
        collect_topics(recommendations)
        collect_topics(history)

        # Prioritize topics with the lowest accuracy.
        topics = sorted(
            topic_accuracy,
            key=lambda topic: topic_accuracy[topic],
        )

        if not topics:
            st.info(
                "Complete an assessment or quiz first so your study plan "
                "can use your learning performance."
            )
            return

        task_templates = [
            ("Revision", 10),
            ("Focused learning", 25),
            ("Practice questions", 20),
            ("Quick recap", 5),
        ]

        payload = {"tasks": []}

        for day in range(1, 8):
            topic = topics[(day - 1) % len(topics)]

            for title, duration in task_templates:
                payload["tasks"].append(
                    {
                        "day_number": day,
                        "topic": topic,
                        "task_title": title,
                        "duration_minutes": duration,
                    }
                )

        try:
            create_response = requests.post(
                f"{plan_url}/generate",
                json=payload,
                timeout=15,
            )
            create_response.raise_for_status()
            plan_data = create_response.json()
            tasks = plan_data.get("tasks", [])

        except requests.RequestException as exc:
            st.error(f"Could not save your study plan: {exc}")
            return

    if not tasks:
        st.warning("No study tasks were returned by the API.")
        return

    # 3. Display progress using the latest database values.
    completed = sum(
        bool(task["is_completed"]) for task in tasks
    )
    total = len(tasks)
    percentage = round(completed / total * 100, 2) if total else 0

    
    st.progress(percentage / 100)
    st.write(
        f"**Overall Progress:** {completed}/{total} tasks completed "
        f"({percentage}%)"
    )

    
    # Study streak dashboard
    st.subheader("🔥 Study Streak")

    try:
        streak_response = requests.get(
            f"{api_url}/study-plan/{user_id}/streak",
            timeout=10,
        )
        streak_response.raise_for_status()
        streak_data = streak_response.json()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "🔥 Current Streak",
            f"{streak_data['current_streak']} days",
        )

        col2.metric(
            "🏆 Longest Streak",
            f"{streak_data['longest_streak']} days",
        )

        col3.metric(
            "📅 Total Study Days",
            streak_data["study_days"],
        )

    except requests.RequestException:
        st.warning("Unable to load study streak. Please try again.")


    # Daily study summaries
    st.subheader("📊 Daily Study Summary")
    
    # Weekly study performance chart
    st.subheader("📈 Weekly Study Performance")

    chart_data = []

    for day in range(1, 8):
        day_tasks = [
            task for task in tasks
            if task["day_number"] == day
        ]

        completed_count = sum(
            bool(task["is_completed"])
            for task in day_tasks
        )

        pending_count = len(day_tasks) - completed_count

        chart_data.append({
            "Day": f"Day {day}",
            "Completed": completed_count,
            "Pending": pending_count,
        })

    if chart_data:
        st.bar_chart(
            chart_data,
            x="Day",
            y=["Completed", "Pending"],
        )

    
    # Study achievements
    st.subheader("🏆 Study Achievements")

    if completed >= 1:
        st.success("🌱 First Step — You completed your first task!")

    if completed >= 5:
        st.success("🔥 Getting Started — You completed 5 tasks!")

    if completed >= 10:
        st.success("⭐ Consistent Learner — You completed 10 tasks!")

    if completed >= 20:
        st.success("🚀 Learning Champion — You completed 20 tasks!")

    if total > 0 and completed == total:
        st.balloons()
        st.success("🎉 Study Plan Master — All tasks completed!")


    daily_summary = []

    for day in range(1, 8):
        day_tasks = [
            task for task in tasks
            if task["day_number"] == day
        ]

        if not day_tasks:
            continue

        day_completed = sum(
            bool(task["is_completed"]) for task in day_tasks
        )

        minutes_completed = sum(
            task["duration_minutes"]
            for task in day_tasks
            if task["is_completed"]
        )

        total_minutes = sum(
            task["duration_minutes"] for task in day_tasks
        )

        day_percentage = round(
            day_completed / len(day_tasks) * 100, 1
        )

        daily_summary.append({
            "Day": f"Day {day}",
            "Tasks Completed": f"{day_completed}/{len(day_tasks)}",
            "Study Time": f"{minutes_completed}/{total_minutes} min",
            "Progress (%)": day_percentage,
        })

    for item in daily_summary:
        with st.container(border=True):
            st.write(f"### {item['Day']}")
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Tasks",
                item["Tasks Completed"],
            )
            col2.metric(
                "Study time",
                item["Study Time"],
            )
            col3.metric(
                "Progress",
                f"{item['Progress (%)']}%",
            )

            st.progress(item["Progress (%)"] / 100)


    # 4. Display daily tasks and persist checkbox changes.
    for day in range(1, 8):
        day_tasks = [
            task
            for task in tasks
            if task["day_number"] == day
        ]

        if not day_tasks:
            continue

        st.subheader(f"Day {day}")

        for task in day_tasks:
            task_id = task["id"]
            widget_key = f"saved_plan_{user_id}_task_{task_id}"

            # Initialize each checkbox before creating its widget.
            if widget_key not in st.session_state:
                st.session_state[widget_key] = bool(
                    task["is_completed"]
                )

            # Callback runs when the checkbox changes.
            def save_task_completion(
                api_url=plan_url,
                tid=task_id,
                key=widget_key,
                uid=user_id,
            ):
                desired_status = bool(st.session_state[key])

                try:
                    save_response = requests.patch(
                        f"{api_url}/tasks/{tid}",
                        json={"is_completed": desired_status},
                        timeout=10,
                    )
                    save_response.raise_for_status()

                    st.session_state[
                        f"save_error_{uid}_{tid}"
                    ] = None

                except requests.RequestException as exc:
                    st.session_state[
                        f"save_error_{uid}_{tid}"
                    ] = str(exc)

            st.checkbox(
                f'{task["topic"]} — {task["task_title"]} '
                f'({task["duration_minutes"]} min)',
                key=widget_key,
                on_change=save_task_completion,
            )

            # Display any saved API error without changing the widget.
            error_key = f"save_error_{user_id}_{task_id}"
            save_error = st.session_state.get(error_key)

            if save_error:
                st.error(
                    f"Could not save task {task_id}: {save_error}"
                )
