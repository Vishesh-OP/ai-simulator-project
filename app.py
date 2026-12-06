import json
import streamlit as st

from database import init_db, list_recent_attempts, save_attempt
from interview_engine import (
    DEFAULT_MODEL,
    AnswerEvaluation,
    GeneratedQuestion,
    evaluate_answer,
    generate_questions,
    resolve_api_key,
)

st.set_page_config(
    page_title="AI Interview Simulator",
    page_icon="🎤",
    layout="wide",
)

init_db()

# Initialize session state
if "questions" not in st.session_state:
    st.session_state.questions = []
if "q_index" not in st.session_state:
    st.session_state.q_index = 0
if "evaluations" not in st.session_state:
    st.session_state.evaluations = {}
if "session_meta" not in st.session_state:
    st.session_state.session_meta = {}

with st.sidebar:
    st.header("⚙️ Configuration")
    ui_api_key = st.text_input(
        "Gemini API Key (optional if in .env)",
        type="password",
        help="Get a key from Google AI Studio. Falls back to GEMINI_API_KEY in .env.",
    )
    model_name = st.text_input("Gemini Model", value=DEFAULT_MODEL)

    st.divider()
    st.subheader("Interview Setup")
    role = st.text_input("Target Role", value="Data Scientist")
    experience_level = st.selectbox(
        "Experience Level",
        ["Junior", "Mid", "Senior", "Staff"],
        index=1,
    )
    focus_area = st.selectbox(
        "Focus Area",
        ["Mixed (Technical + Behavioral)", "Technical & System Design", "Behavioral & Leadership"],
    )
    num_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=5)
    job_context = st.text_area(
        "Job Description / Key Skills (Optional)",
        placeholder="Paste JD highlights, stack requirements, or resume focus areas...",
        height=110,
    )

    if st.button("🚀 Generate Interview Questions", type="primary", use_container_width=True):
        try:
            api_key = resolve_api_key(ui_api_key)
            with st.spinner("Generating tailored interview questions..."):
                questions = generate_questions(
                    api_key=api_key,
                    role=role.strip() or "Software Engineer",
                    experience_level=experience_level,
                    focus_area=focus_area,
                    num_questions=num_questions,
                    job_context=job_context,
                    model_name=model_name.strip() or DEFAULT_MODEL,
                )
            st.session_state.questions = [q.model_dump() for q in questions]
            st.session_state.q_index = 0
            st.session_state.evaluations = {}
            st.session_state.session_meta = {
                "role": role.strip() or "Software Engineer",
                "experience_level": experience_level,
                "model_name": model_name.strip() or DEFAULT_MODEL,
            }
            st.success(f"Generated {len(questions)} questions!")
        except Exception as exc:
            st.error(f"Could not generate questions: {exc}")

st.title("🎤 AI Interview Simulator")
st.caption(
    "Practice role-specific interviews with structured AI rubrics, follow-up probes, "
    "ideal answer outlines, and SQLite progress tracking."
)

tab_interview, tab_history = st.tabs(["🎯 Mock Interview", "📊 Past Attempts & Export"])

with tab_interview:
    if not st.session_state.questions:
        st.info("Configure your target role in the sidebar and click **Generate Interview Questions** to begin.")
    else:
        questions_data = st.session_state.questions
        idx = st.session_state.q_index
        current_q = GeneratedQuestion.model_validate(questions_data[idx])
        meta = st.session_state.session_meta

        # Top navigation bar
        nav_cols = st.columns([1, 2, 1])
        with nav_cols[0]:
            if st.button("⬅️ Previous", disabled=(idx == 0), use_container_width=True):
                st.session_state.q_index -= 1
                st.rerun()
        with nav_cols[1]:
            st.markdown(
                f"**Question {idx + 1} of {len(questions_data)}** · "
                f"`{current_q.category}` · `{current_q.difficulty}`"
            )
            st.progress((idx + 1) / len(questions_data))
        with nav_cols[2]:
            if st.button("Next ➡️", disabled=(idx >= len(questions_data) - 1), use_container_width=True):
                st.session_state.q_index += 1
                st.rerun()

        st.subheader(current_q.question)
        with st.expander("💡 Key Concepts Expected"):
            st.write(", ".join(current_q.key_concepts))

        answer_key = f"answer_box_{current_q.id}"
        user_answer = st.text_area(
            "Your Answer",
            key=answer_key,
            height=180,
            placeholder="Structure your answer clearly (context, approach/trade-offs, concrete outcome/metrics)...",
        )

        if st.button("✅ Evaluate Answer", type="primary"):
            if not user_answer.strip():
                st.warning("Please write an answer before requesting evaluation.")
            else:
                try:
                    api_key = resolve_api_key(ui_api_key)
                    with st.spinner("Evaluating your answer against role rubric..."):
                        evaluation = evaluate_answer(
                            api_key=api_key,
                            role=meta.get("role", role),
                            experience_level=meta.get("experience_level", experience_level),
                            question_item=current_q,
                            user_answer=user_answer,
                            model_name=meta.get("model_name", model_name),
                        )
                    eval_dict = evaluation.model_dump()
                    st.session_state.evaluations[str(current_q.id)] = eval_dict
                    save_attempt(
                        role=meta.get("role", role),
                        experience_level=meta.get("experience_level", experience_level),
                        category=current_q.category,
                        question_text=current_q.question,
                        user_answer=user_answer,
                        evaluation_dict=eval_dict,
                    )
                except Exception as exc:
                    st.error(f"Evaluation failed: {exc}")

        saved_eval = st.session_state.evaluations.get(str(current_q.id))
        if saved_eval:
            ev = AnswerEvaluation.model_validate(saved_eval)
            st.divider()
            st.subheader("📋 AI Evaluation & Rubric")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Overall Score", f"{ev.score_out_of_10:.1f} / 10")
            m2.metric("Technical Accuracy", f"{ev.technical_accuracy:.1f} / 10")
            m3.metric("Clarity", f"{ev.communication_clarity:.1f} / 10")
            m4.metric("Role Relevance", f"{ev.role_relevance:.1f} / 10")

            st.markdown(f"**Hiring Signal:** `{ev.verdict}`")

            col_s, col_i = st.columns(2)
            with col_s:
                st.markdown("**✅ Strengths**")
                for s in ev.strengths:
                    st.markdown(f"- {s}")
            with col_i:
                st.markdown("**🛠️ Areas to Improve**")
                for imp in ev.improvements:
                    st.markdown(f"- {imp}")

            st.markdown("**📌 Ideal Answer Outline**")
            st.info(ev.ideal_answer_outline)

            st.markdown("**🔎 Likely Follow-Up Question**")
            st.write(f"> {ev.follow_up_question}")

with tab_history:
    attempts = list_recent_attempts(limit=30)
    if not attempts:
        st.info("No evaluated answers saved yet. Complete a question in **Mock Interview** to build your history.")
    else:
        avg_score = sum(a["score_out_of_10"] for a in attempts) / len(attempts)
        c1, c2 = st.columns(2)
        c1.metric("Saved Evaluations", len(attempts))
        c2.metric("Average Score", f"{avg_score:.2f} / 10")

        st.download_button(
            label="⬇️ Download History (JSON)",
            data=json.dumps(attempts, indent=2),
            file_name="interview_attempts.json",
            mime="application/json",
        )

        for item in attempts:
            with st.expander(
                f"[{item['score_out_of_10']:.1f}/10] {item['role']} ({item['experience_level']}) — "
                f"{item['question_text'][:80]}..."
            ):
                st.caption(f"Recorded: {item['created_at']} · Verdict: {item['verdict']}")
                st.markdown(f"**Question:** {item['question_text']}")
                st.markdown(f"**Your Answer:** {item['user_answer']}")
                ev_data = item.get("evaluation", {})
                if ev_data.get("ideal_answer_outline"):
                    st.markdown(f"**Ideal Outline:** {ev_data['ideal_answer_outline']}")