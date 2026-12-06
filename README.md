# AI Interview Simulator

An LLM-powered interview practice application built with Python, Streamlit,
Google Gemini and SQLite. It generates role-specific interview questions,
evaluates candidate answers using a structured rubric, and stores interview
history for review.

## Features

- Role, experience, skills, interview type and difficulty configuration
- AI-generated technical and behavioural questions
- Structured JSON responses from Gemini
- Answer evaluation across relevance, accuracy, depth and clarity
- Weighted score calculated in Python
- SQLite storage for interviews and answers
- Performance dashboard and interview history
- Downloadable JSON report
- Basic automated tests

## Project structure

```text
ai_interview_simulator/
├── app.py
├── interview_engine.py
├── database.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── secrets.toml.example
└── tests/
    └── test_engine.py
```

## Requirements

- Python 3.10 or newer
- A Gemini API key
- Internet connection for Gemini API calls

## Setup on Windows (VS Code)

1. Extract the project ZIP.
2. Open the extracted `ai_interview_simulator` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it:

   ```powershell
   .venv\\Scripts\\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt terminal and run:

   ```cmd
   .venv\\Scripts\\activate.bat
   ```

6. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Create a `.env` file by copying `.env.example`, then add your Gemini API key.
   Alternatively, copy `.streamlit/secrets.toml.example` to
   `.streamlit/secrets.toml` and add your key there.

8. Start the application:

   ```bash
   streamlit run app.py
   ```

## Run tests

```bash
pytest -v
```

The tests that call the Gemini API are not included in the default test suite.
Manual testing with a valid API key is required for end-to-end verification.

## Evaluation rubric

The final score is calculated in Python:

- Relevance: 25%
- Accuracy: 35%
- Depth: 25%
- Clarity: 15%

The LLM supplies the four dimension scores and written feedback. The application
validates the score ranges and calculates the weighted total itself. LLM
evaluation is subjective and should be validated against human-rated examples
before making strong claims about evaluation accuracy.

## Security and privacy

- Never commit `.env` or `.streamlit/secrets.toml`.
- Do not upload private candidate answers or personal data to a public repository.
- Candidate answers are sent to the configured Gemini API for evaluation.
- SQLite stores interview questions, answers and feedback locally in
  `interviews.db`. Protect this file if it contains personal information.

## Limitations

- This is an LLM-powered application, not a model trained from scratch.
- The quality of questions and evaluations depends on the model response.
- The application does not yet parse resumes, use a vector database, or train
  a machine-learning model.
- Confirm that the configured Gemini model is available to your API key.
