# Robot Chat Backend API

Backend RESTful API for robot chat with Gemini integration.

## Setup

1. Install dependencies using uv:
```bash
uv sync
```

2. Create a `.env` file in the `backend` directory:
```env
GOOGLE_API_KEY=your_google_api_key_here
OPENAI_API_KEY=your_openai_api_key_for_trace
```

3. Run the server:
```bash
uv run python app.py
```

Or using uvicorn directly:
```bash
uv run uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### POST /chat
Main chat endpoint. Sends a prompt and receives a response.

**Request:**
```json
{
  "prompt": "What is the sky?",
  "session_id": "default"
}
```

**Response:**
```json
{
  "response": "The sky is the big blue space above us where the sun, clouds, and stars are!",
  "questions_remaining": 2
}
```

### GET /session/{session_id}/status
Get the status of a session (how many questions remaining).

**Response:**
```json
{
  "session_id": "default",
  "questions_asked": 1,
  "questions_remaining": 2
}
```

### GET /session/{session_id}/reset
Reset a session's chat history.

### GET /
Health check endpoint.

## Features

- ✅ RESTful API with FastAPI
- ✅ Gemini 2.0 Flash integration via Agent SDK
- ✅ Chat history management (3-question context window)
- ✅ Trace support for debugging
- ✅ CORS enabled for Android app
- ✅ Session management
- ✅ Kid-friendly responses with safety guardrails

