from pathlib import Path
from unittest.mock import MagicMock, patch

from database import init_db, list_recent_attempts, save_attempt
from interview_engine import GeneratedQuestion, evaluate_answer, generate_questions


def test_generate_questions_structured_output():
    mock_json = """
    {
      "role": "Backend Engineer",
      "questions": [
        {
          "id": 1,
          "category": "System Design",
          "difficulty": "Mid",
          "question": "How would you design a rate limiter for a public REST API?",
          "key_concepts": ["Token bucket", "Redis", "Race conditions", "429 responses"]
        }
      ]
    }
    """
    mock_response = MagicMock()
    mock_response.text = mock_json

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("interview_engine.get_client", return_value=mock_client):
        questions = generate_questions(
            api_key="test-key",
            role="Backend Engineer",
            experience_level="Mid",
            focus_area="Technical & System Design",
            num_questions=1,
        )

    assert len(questions) == 1
    assert questions[0].id == 1
    assert questions[0].category == "System Design"


def test_evaluate_answer_structured_output():
    mock_json = """
    {
      "score_out_of_10": 8.5,
      "technical_accuracy": 8.5,
      "communication_clarity": 8.5,
      "role_relevance": 8.5,
      "verdict": "Hire Signal",
      "strengths": ["Explained Redis atomic operations"],
      "improvements": ["Mention burst handling trade-offs"],
      "ideal_answer_outline": "Compare fixed window, sliding window, and token bucket with Lua scripts.",
      "follow_up_question": "How do you handle Redis failover without failing open or closed unexpectedly?"
    }
    """
    mock_response = MagicMock()
    mock_response.text = mock_json

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    q = GeneratedQuestion(
        id=1,
        category="System Design",
        difficulty="Mid",
        question="How would you design a rate limiter?",
        key_concepts=["Redis", "Token bucket"],
    )

    with patch("interview_engine.get_client", return_value=mock_client):
        ev = evaluate_answer(
            api_key="test-key",
            role="Backend Engineer",
            experience_level="Mid",
            question_item=q,
            user_answer="I would use Redis with token bucket and atomic scripts.",
        )

    assert ev.score_out_of_10 == 8.5
    assert ev.verdict == "Hire Signal"


def test_sqlite_save_and_list(tmp_path: Path):
    db_file = tmp_path / "test_sim.db"
    init_db(db_file)
    save_attempt(
        role="Data Scientist",
        experience_level="Junior",
        category="Technical",
        question_text="Explain precision vs recall.",
        user_answer="Precision measures positive predictive value; recall measures true positive rate.",
        evaluation_dict={"score_out_of_10": 9.0, "verdict": "Strong Hire Signal"},
        db_path=db_file,
    )
    rows = list_recent_attempts(limit=5, db_path=db_file)
    assert len(rows) == 1
    assert rows[0]["score_out_of_10"] == 9.0