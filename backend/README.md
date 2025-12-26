# ConfiTalk Cloud Backend

FastAPI backend for ConfiTalk Cloud - Multi-tenant SaaS platform for IELTS speaking preparation with adaptive bilingual coaching.

## Features

- **Speech-to-Text**: Deepgram Nova-3 for accurate transcription
- **Text-to-Speech**: Azure TTS with bilingual synthesis support
- **LLM**: Google Gemini 2.5 Flash for coaching and evaluation
- **IELTS Evaluation**: Official 4-criteria scoring (Fluency, Lexical, Grammar, Pronunciation)
- **Authentication**: Clerk JWT verification with role-based access
- **Database**: Supabase PostgreSQL with Row Level Security
- **Storage**: Cloudflare R2 for audio files and reports

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL (via Supabase)
- API Keys for:
  - Deepgram
  - Azure Speech Services
  - Google Gemini
  - Clerk
  - Cloudflare R2

### Installation

1. **Clone the repository**
```bash
cd /home/determ/Projects/ConfiTalk-Cloud/backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. **Run the application**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Health Check
- `GET /health` - Service health status
- `GET /health/ready` - Readiness probe
- `GET /health/live` - Liveness probe

### Webhooks
- `POST /api/webhooks/clerk` - Clerk user sync webhook

### Student APIs
- `GET /api/student/dashboard` - Dashboard statistics
- `GET /api/student/progress` - Detailed progress tracking
- `GET /api/student/sessions` - Session history
- `GET /api/student/classes` - Enrolled classes
- `GET /api/student/assignments` - Assigned curricula
- `GET /api/student/profile` - User profile
- `PUT /api/student/preferences` - Update preferences

### Teacher APIs
- `GET /api/teacher/dashboard` - Teacher dashboard
- `GET /api/teacher/classes` - List classes
- `POST /api/teacher/classes` - Create class
- `GET /api/teacher/classes/{id}` - Class details
- `PUT /api/teacher/classes/{id}` - Update class
- `DELETE /api/teacher/classes/{id}` - Delete class
- `POST /api/teacher/classes/{id}/students` - Add student
- `DELETE /api/teacher/classes/{id}/students/{student_id}` - Remove student
- `GET /api/teacher/curricula` - List curricula
- `POST /api/teacher/curricula` - Create curriculum
- `GET /api/teacher/curricula/{id}` - Curriculum details
- `POST /api/teacher/curricula/{id}/assign` - Assign to class
- `GET /api/teacher/students/{id}` - Student progress
- `GET /api/teacher/classes/{id}/analytics` - Class analytics

### Session APIs
- `POST /api/sessions` - Create session
- `GET /api/sessions/{id}` - Get session
- `POST /api/sessions/{id}/transcribe` - Speech-to-text
- `POST /api/sessions/{id}/synthesize` - Text-to-speech
- `POST /api/sessions/{id}/brainstorm` - Brainstorming help
- `POST /api/sessions/{id}/phrases` - Get useful phrases
- `POST /api/sessions/{id}/feedback` - Get feedback
- `POST /api/sessions/{id}/evaluate` - IELTS evaluation

## Architecture

```
backend/
├── app/
│   ├── api/
│   │   ├── routes/          # API route handlers
│   │   │   ├── health.py    # Health checks
│   │   │   ├── webhooks.py  # Webhook handlers
│   │   │   ├── student.py   # Student endpoints
│   │   │   ├── teacher.py   # Teacher endpoints
│   │   │   └── session.py   # Session & AI endpoints
│   │   └── deps.py          # FastAPI dependencies
│   ├── core/
│   │   ├── config.py        # Settings from env vars
│   │   ├── security.py      # Clerk JWT verification
│   │   └── database.py      # Supabase client
│   ├── services/
│   │   ├── stt.py           # Deepgram STT
│   │   ├── tts.py           # Azure TTS (bilingual)
│   │   ├── llm.py           # Gemini LLM
│   │   ├── ielts.py         # IELTS evaluator
│   │   └── storage.py       # R2 storage
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   └── main.py              # FastAPI app entry
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Bilingual Coaching

The system supports adaptive bilingual coaching with automatic English/Native language mixing based on proficiency level:

- **Beginner**: 50% English, 50% Native Language
- **Intermediate**: 75% English, 25% Native Language
- **Advanced**: 95% English, 5% Native Language

The LLM outputs text with `[EN]` and `[L1]` markers, which the TTS service uses to synthesize with appropriate voices.

## IELTS Evaluation

The evaluator combines:
1. **Heuristic Analysis**: Fast, rule-based scoring
2. **LLM Enhancement**: Detailed feedback with specific examples

Scores all 4 official IELTS criteria:
- Fluency and Coherence
- Lexical Resource
- Grammatical Range and Accuracy
- Pronunciation (estimated from text)

## Docker

### Build
```bash
docker build -t confitalk-backend .
```

### Run
```bash
docker run -p 8000:8000 --env-file .env confitalk-backend
```

## Development

### Code Style
- Follow PEP 8
- Use type hints
- Document functions with docstrings
- Log errors and important events

### Testing
```bash
pytest tests/
```

## Security

- All API endpoints (except health and webhooks) require authentication
- JWT tokens verified using Clerk's public keys
- Role-based access control (student, teacher, admin)
- Row Level Security in Supabase

## License

Proprietary - ConfiTalk
