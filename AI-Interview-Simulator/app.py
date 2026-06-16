import streamlit as st
from openai import OpenAI

# ---------------------------------------------------
# AI Interview Simulator
# Generates role-specific questions and evaluates answers
# ---------------------------------------------------

st.set_page_config(page_title="AI Interview Simulator", page_icon="🎤", layout="centered")

st.title("🎤 AI Interview Simulator")
st.write("Practice interviews for any role. Get AI-generated questions and instant feedback on your answers.")

# ---------------- API KEY ----------------
api_key = st.sidebar.text_input("Enter your OpenAI API Key", type="password")

if api_key:
    client = OpenAI(api_key=api_key)
else:
    st.warning("Please enter your OpenAI API key in the sidebar to use this app.")
    st.stop()

# ---------------- SESSION STATE ----------------
if "questions" not in st.session_state:
    st.session_state.questions = []
if "current_q" not in st.session_state:
    st.session_state.current_q = 0
if "feedbacks" not in st.session_state:
    st.session_state.feedbacks = []

# ---------------- INPUTS ----------------
role = st.text_input("Enter the job role you're preparing for", placeholder="e.g. Data Scientist, Software Engineer")
num_questions = st.slider("Number of questions", 1, 10, 5)

# ---------------- GENERATE QUESTIONS ----------------
if st.button("Generate Interview Questions"):
    if not role:
        st.error("Please enter a job role first.")
    else:
        with st.spinner("Generating questions..."):
            prompt = f"""You are an experienced technical interviewer.
Generate {num_questions} interview questions for the role of "{role}".
Mix technical and behavioral questions.
Return only the questions as a numbered list, no extra text."""

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
            )

            text = response.choices[0].message.content
            # Split into individual questions
            questions = [line.strip() for line in text.split("\n") if line.strip() and line[0].isdigit()]
            # Clean numbering like "1. ..." -> "..."
            questions = [q.split(".", 1)[1].strip() if "." in q[:3] else q for q in questions]

            st.session_state.questions = questions
            st.session_state.current_q = 0
            st.session_state.feedbacks = [None] * len(questions)

        st.success("Questions generated! Scroll down to start answering.")

# ---------------- DISPLAY QUESTIONS & ANSWER BOX ----------------
if st.session_state.questions:
    st.divider()
    idx = st.session_state.current_q
    total = len(st.session_state.questions)

    st.subheader(f"Question {idx + 1} of {total}")
    st.write(st.session_state.questions[idx])

    answer = st.text_area("Your Answer", key=f"answer_{idx}", height=150)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Submit & Get Feedback"):
            if not answer.strip():
                st.error("Please write an answer first.")
            else:
                with st.spinner("Evaluating your answer..."):
                    eval_prompt = f"""You are an expert interview coach.

Question: {st.session_state.questions[idx]}
Candidate's Answer: {answer}

Evaluate the answer on:
1. Relevance to the question
2. Clarity and structure
3. Depth of knowledge shown

Give a score out of 10, then 3-4 lines of constructive feedback on how to improve."""

                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": eval_prompt}],
                    )

                    feedback = response.choices[0].message.content
                    st.session_state.feedbacks[idx] = feedback

    if st.session_state.feedbacks[idx]:
        st.divider()
        st.markdown("### 📝 Feedback")
        st.write(st.session_state.feedbacks[idx])

    with col2:
        if idx < total - 1:
            if st.button("Next Question ➡️"):
                st.session_state.current_q += 1
                st.rerun()
        else:
            st.info("This is the last question.")

    # ---------------- FINAL SUMMARY ----------------
    if all(f is not None for f in st.session_state.feedbacks) and total > 0:
        st.divider()
        st.subheader("✅ Interview Complete!")
        st.write("You've answered all questions. Review your feedback above for each question to improve.")
