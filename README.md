# TestPilot AI – AI-Powered REST API Test Case Generator

TestPilot AI is a full-stack developer tool that automatically generates structured, comprehensive REST API test suites using a Large Language Model (Groq API). Rebuilt from the ground up with **Python (FastAPI)** on the backend and **React 18 + Vite** on the frontend, it preserves the dark developer-tool workflow of the original TestPilot AI project while improving modularity, validation, error handling, and test coverage.

---

## Features

- **Automated Test Suite Generation**: Generates Positive, Negative, Edge-Case, Boundary-Value, Input Validation, and Auth/Security test scenarios from an endpoint's HTTP method, URL, description, and optional JSON payload.
- **Structured JSON Output**: Every test case includes a unique ID, title, category, priority (`High`, `Medium`, `Low`), description, request payload, expected HTTP status code, and expected response, along with explicit assumptions.
- **Secure API Key Handling**: Supports both an in-memory session modal in the React UI (`X-Groq-Api-Key` header, never persisted in `localStorage`) and an optional server-side `GROQ_API_KEY` environment variable.
- **Interactive Results Dashboard**:
  - Category-wise summary cards (`Total`, `Positive`, `Negative`, `Edge Cases`, `Validation`).
  - Responsive 3-column test case grid with category color accents and priority badges.
  - Expand/Collapse individual cards or all cards at once.
  - One-click **Copy JSON**, **Download JSON**, and **Clear Results**.
- **Resilient LLM Pipeline**: Markdown fence stripping, JSON extraction, Pydantic schema validation, automatic retries for malformed LLM output, and safe handling of timeouts, rate limits, and auth errors.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, pydantic-settings, HTTPX, python-dotenv |
| **AI Integration** | Groq OpenAI-compatible Chat Completions API (`GROQ_MODEL` configurable via `.env`) |
| **Frontend** | React 18, Vite, JavaScript, HTML5, Custom CSS, Fetch API |
| **Testing** | Pytest, pytest-asyncio, FastAPI `TestClient`, `httpx.MockTransport` |

---

## Architecture

```mermaid
flowchart LR
    UI["React 18 + Vite Frontend"] -->|"POST /api/testcases/generate\n(X-Groq-Api-Key header)"| API["FastAPI Route"]
    API --> Val["Pydantic Request Validation"]
    Val --> Svc["TestCaseService"]
    Svc --> Prompt["PromptService"]
    Prompt --> Groq["GroqService (HTTPX)"]
    Groq -->|"Chat Completions API"| LLM["Groq LLM"]
    LLM -->|"Raw JSON"| Parser["JSON Parser & Pydantic Validator"]
    Parser -->|"Structured TestCaseGenerateResponse"| UI
```

---

## Folder Structure

```text
TestPilotAI/
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   │   └── test_cases.py       # /api/health and /api/testcases/generate
│   │   ├── core/
│   │   │   └── config.py           # Environment-based Settings
│   │   ├── exceptions/
│   │   │   └── handlers.py         # Custom exceptions & global handlers
│   │   ├── schemas/
│   │   │   ├── request.py          # Request models & HTTP method enum
│   │   │   └── response.py         # Response & test case models
│   │   ├── services/
│   │   │   ├── groq_service.py     # Async Groq API client with retries
│   │   │   ├── prompt_service.py   # Structured prompt engineering
│   │   │   └── test_case_service.py# Orchestration & category counting
│   │   ├── utils/
│   │   │   ├── json_parser.py      # Fence stripping & schema validation
│   │   │   └── validators.py       # Endpoint, description, JSON body validators
│   │   └── main.py                 # FastAPI app, CORS, request size limit
│   ├── tests/
│   │   ├── test_api.py             # Endpoint & error-handling tests
│   │   └── test_services.py        # Parser, prompt, and retry unit tests
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ApiInput.jsx
│   │   │   ├── ApiKeyModal.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── ResultSection.jsx
│   │   │   └── TestCaseCard.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Prerequisites

- **Python** 3.11 or higher
- **Node.js** 18+ and **npm**
- A **Groq API Key** (free tier available at [console.groq.com](https://console.groq.com))

---

## Setup & Installation

### 1. Backend Setup (Python)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Groq API Key & Environment Configuration

Copy `.env.example` to `.env` inside `backend/`:

```powershell
copy backend\.env.example backend\.env
```

Edit `backend/.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_API_URL=https://api.groq.com/openai/v1/chat/completions
GROQ_TIMEOUT_SECONDS=30
FRONTEND_URL=http://localhost:5173
APP_VERSION=1.0
MAX_REQUEST_BODY_BYTES=65536
```

> **Note:** You can leave `GROQ_API_KEY` blank in `backend/.env` and enter your key directly in the UI via the **Set API Key** button. Keys entered in the UI are stored only in React memory for the current session.

### 3. Frontend Installation

```powershell
cd frontend
npm install
```

---

## Running the Application

Start the **FastAPI backend** (port `8000`):

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

In a second terminal, start the **React + Vite frontend** (port `5173`):

```powershell
npm --prefix frontend run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## API Endpoint Documentation

### `GET /api/health`

Returns service health and whether a server-side `GROQ_API_KEY` is configured (without exposing the key).

### `POST /api/testcases/generate`

Generates structured REST API test cases.

- **Headers**:
  - `Content-Type: application/json`
  - `X-Groq-Api-Key: <your-key>` (optional if `GROQ_API_KEY` is set in `backend/.env`)

#### Sample Request

```json
{
  "method": "POST",
  "endpoint": "/api/users",
  "description": "Creates a new user account with name and email fields.",
  "request_body": {
    "name": "John",
    "email": "john@example.com"
  }
}
```

#### Sample Generated Response

```json
{
  "success": true,
  "test_cases": [
    {
      "id": "TC-001",
      "title": "Create user with valid payload",
      "category": "Positive",
      "description": "Verify that a valid name and email creates a new user account.",
      "request_payload": {
        "name": "John",
        "email": "john@example.com"
      },
      "expected_status_code": 201,
      "expected_response": {
        "id": "usr_123",
        "name": "John",
        "email": "john@example.com"
      },
      "priority": "High"
    }
  ],
  "category_counts": {
    "total": 1,
    "positive": 1,
    "negative": 0,
    "edge_case": 0,
    "validation": 0
  },
  "metadata": {
    "method": "POST",
    "endpoint": "/api/users",
    "model": "llama-3.3-70b-versatile",
    "assumptions": [
      "Assumes email uniqueness is enforced and JSON responses are returned."
    ],
    "is_mock": false
  }
}
```

---

## Testing

The backend test suite uses **Pytest** and **mocked Groq HTTP responses** (`httpx.MockTransport`), so no live Groq API key is required to run automated tests:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -v
```

To verify the frontend production bundle:

```powershell
npm --prefix frontend run build
```

---

## Screenshots

- **Main Interface**: Dark developer-tool layout with HTTP method selector, URL input, `Description` / `Body` tabs, and `Set API Key` modal.
- **Generated Results**: Category summary cards, 3-column test case grid, expandable request/response payloads, and JSON export controls.

---

## Future Enhancements

- OpenAPI / Swagger file import to batch-generate test suites across multiple endpoints.
- Export generated test cases directly as Pytest or Postman collection files.
- Configurable temperature and test case count controls in the UI.
