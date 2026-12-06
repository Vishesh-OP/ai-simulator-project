import os
from typing import List, Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


class GeneratedQuestion(BaseModel):
    id: int = Field(description="1-based question number")
    category: Literal["Technical", "Behavioral", "System Design", "Situational"]
    difficulty: Literal["Junior", "Mid", "Senior", "Staff"]
    question: str = Field(description="Clear, realistic interview question tailored to the role")
    key_concepts: List[str] = Field(description="3 to 5 key topics or signals expected in a strong answer")


class QuestionBatch(BaseModel):
    role: str
    questions: List[GeneratedQuestion]


class AnswerEvaluation(BaseModel):
    score_out_of_10: float = Field(ge=0.0, le=10.0, description="Overall score from 0.0 to 10.0")
    technical_accuracy: float = Field(ge=0.0, le=10.0)
    communication_clarity: float = Field(ge=0.0, le=10.0)
    role_relevance: float = Field(ge=0.0, le=10.0)
    verdict: Literal["Strong Hire Signal", "Hire Signal", "Borderline", "Needs Improvement"]
    strengths: List[str] = Field(description="What the candidate did well")
    improvements: List[str] = Field(description="Specific gaps or missing details")
    ideal_answer_outline: str = Field(description="Concise structure or example of a strong response")
    follow_up_question: str = Field(description="A realistic follow-up probe based on the answer")


def resolve_api_key(ui_api_key: str | None = None) -> str:
    """Resolve Gemini API key from UI input, environment variable, or Streamlit secrets."""
    if ui_api_key and ui_api_key.strip():
        return ui_api_key.strip()

    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    try:
        import streamlit as st

        secret_key = st.secrets.get("GEMINI_API_KEY", "")
        if secret_key and str(secret_key).strip():
            return str(secret_key).strip()
    except Exception:
        pass

    raise ValueError(
        "Missing GEMINI_API_KEY. Enter it in the sidebar, set GEMINI_API_KEY in .env, "
        "or add it to .streamlit/secrets.toml."
    )


def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def generate_questions(
    api_key: str,
    role: str,
    experience_level: str,
    focus_area: str,
    num_questions: int,
    job_context: str = "",
    model_name: str = DEFAULT_MODEL,
) -> List[GeneratedQuestion]:
    client = get_client(api_key)
    context_block = f"\nAdditional Job / Resume Context:\n{job_context.strip()}" if job_context.strip() else ""

    prompt = f"""
You are a seasoned hiring manager and technical interviewer.
Generate {num_questions} high-signal interview questions for:
- Target Role: {role}
- Experience Level: {experience_level}
- Interview Focus: {focus_area}{context_block}

Rules:
- Avoid generic trivia; test real-world judgment, trade-offs, and practical execution.
- Match question depth to the {experience_level} level.
- Assign sequential IDs starting at 1.
""".strip()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=QuestionBatch,
            temperature=0.6,
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response while generating questions.")

    batch = QuestionBatch.model_validate_json(response.text)
    return batch.questions


def evaluate_answer(
    api_key: str,
    role: str,
    experience_level: str,
    question_item: GeneratedQuestion,
    user_answer: str,
    model_name: str = DEFAULT_MODEL,
) -> AnswerEvaluation:
    client = get_client(api_key)

    prompt = f"""
You are an objective, constructive interviewer evaluating a candidate for a {experience_level} {role} role.

Question ({question_item.category} - {question_item.difficulty}):
{question_item.question}

Expected Key Concepts:
{", ".join(question_item.key_concepts)}

Candidate's Answer:
{user_answer.strip()}

Evaluate fairly and accurately:
- Score technical accuracy, communication clarity, role relevance, and overall score (0.0 to 10.0).
- Point out concrete strengths and specific missing points.
- Provide a concise ideal answer outline and one sharp follow-up question.
""".strip()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AnswerEvaluation,
            temperature=0.3,
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response while evaluating the answer.")

    return AnswerEvaluation.model_validate_json(response.text)