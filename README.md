# Quiz App

An asynchronous FastAPI service that generates multiple-choice quiz questions using Groq's OpenAI-compatible chat API.

## Features

- Generates quiz questions for a configured topic
- Produces exactly four options per question
- Ensures that every question has one valid correct answer
- Returns structured JSON responses
- Includes CORS support and a health-check endpoint
- Provides interactive API documentation through FastAPI

## Requirements

- Python 3.10 or newer
- A Groq API key

## Setup

### 1. Create and activate a virtual environment

From the project directory on Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

For Command Prompt:

```bat
venv\Scripts\activate.bat
```

### 2. Install dependencies

```powershell
pip install fastapi uvicorn groq pydantic-settings python-dotenv
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
LLM_API_KEY=your_groq_api_key
NO_OF_QUESTIONS=10
TOPIC=General Knowledge
```

| Variable          | Required | Default             | Description                                    |
| ----------------- | -------- | ------------------- | ---------------------------------------------- |
| `LLM_API_KEY`     | Yes      | None                | Groq API key used to authenticate LLM requests |
| `NO_OF_QUESTIONS` | No       | `10`                | Number of questions generated per request      |
| `TOPIC`           | No       | `General Knowledge` | Topic used for quiz generation                 |

Do not commit `.env` or share your API key.

## Run the application

```powershell
uvicorn main:app --reload
```

The API is available at:

- Application: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API endpoints

### Health check

```http
GET /health
```

Example response:

```json
{
  "status": "working",
  "service": "scheduler"
}
```

### Generate questions

```http
GET /questions/generate
```

The number of questions and topic are read from the environment variables.

Example response:

```json
{
  "question1": {
    "q": "Which planet is known as the Red Planet?",
    "opt1": "Venus",
    "opt2": "Mars",
    "opt3": "Jupiter",
    "opt4": "Saturn",
    "ans": "Mars"
  }
}
```

The response contains `question1` through `questionN`. Each question has exactly four unique options and an `ans` value that matches one of them.

## Project structure

```text
Quiz-app/
├── common_functions/
│   └── questions.py       # Groq prompt and response validation
├── core/
│   └── config.py          # Environment configuration
├── routes/
│   └── question.py        # Quiz API route
├── main.py                # FastAPI application setup
├── requirements.txt       # Python dependencies
└── README.md
```
