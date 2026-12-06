# 🎤 AI Interview Simulator

An AI-powered mock interview application built with [Streamlit](https://streamlit.io/) and [Google Gemini](https://aistudio.google.com/) that generates role-specific interview questions, evaluates candidate answers against structured rubrics, provides ideal answer outlines and follow-up questions, and stores attempt history in SQLite.

## Features

- Role- and experience-level-tailored question generation (Technical, Behavioral, System Design, and Situational)
- Optional job description / key skills context input
- Structured answer evaluation with overall and category scores out of 10, hiring signal verdicts, strengths, improvement areas, ideal answer outlines, and follow-up probes
- Local SQLite persistence (`interview_sim.db`) with past attempt history and JSON export
- Offline Demo Mode fallback when no API key is provided

## Tech Stack

- **Python**
- **Streamlit** (interactive UI)
- **Google Gemini API** (`google-genai` SDK + Pydantic structured outputs)
- **SQLite** (local attempt tracking)
- **pytest** (unit and database tests)

## How to Run Locally

1. Clone the repository and open the project folder:

   ```bash
   git clone [https://github.com/Vishesh-OP/ai-simulator-project.git](https://github.com/Vishesh-OP/ai-simulator-project.git)
   cd ai-simulator-project