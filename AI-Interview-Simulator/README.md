# 🎤 AI Interview Simulator

An AI-powered mock interview tool that generates role-specific interview questions using LLMs and evaluates your answers in real time with detailed feedback and scoring.

## Features
- Generates custom interview questions based on any job role
- Mix of technical and behavioral questions
- Real-time AI evaluation of your answers
- Scoring (out of 10) with constructive feedback
- Simple, clean Streamlit interface

## Tech Stack
- Python
- OpenAI LLM (GPT-4o-mini)
- NLP-based answer evaluation
- Streamlit (frontend)

## How to Run Locally

1. Clone this repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-interview-simulator.git
cd ai-interview-simulator
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Run the app
```bash
streamlit run app.py
```

4. Enter your OpenAI API key in the sidebar when the app opens.

## How It Works
1. Enter the job role you're preparing for (e.g. "Data Scientist")
2. Choose how many questions you want
3. Click "Generate Interview Questions"
4. Answer each question in the text box
5. Get instant AI feedback and a score for your answer
6. Move to the next question and repeat
