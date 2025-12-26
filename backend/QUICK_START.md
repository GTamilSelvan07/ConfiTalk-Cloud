# ConfiTalk Cloud Backend - Quick Start Guide

## Installation (5 minutes)

```bash
# 1. Navigate to backend directory
cd /home/determ/Projects/ConfiTalk-Cloud/backend

# 2. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
nano .env  # Edit with your API keys
```

## Required API Keys

### 1. Deepgram (Speech-to-Text)
- Sign up: https://deepgram.com
- Get API key from console
- Add to `.env`: `DEEPGRAM_API_KEY=...`

### 2. Azure Speech Services (Text-to-Speech)
- Create Azure account: https://azure.microsoft.com
- Create Speech Services resource
- Add to `.env`:
  - `AZURE_SPEECH_KEY=...`
  - `AZURE_SPEECH_REGION=eastus`

### 3. Google Gemini (LLM)
- Get API key: https://aistudio.google.com/app/apikey
- Add to `.env`: `GOOGLE_AI_API_KEY=...`

### 4. Supabase (Database)
- Create project: https://supabase.com
- Go to Settings > API
- Add to `.env`:
  - `SUPABASE_URL=https://xxx.supabase.co`
  - `SUPABASE_ANON_KEY=eyJ...`
  - `SUPABASE_SERVICE_ROLE_KEY=eyJ...`

### 5. Clerk (Authentication)
- Create application: https://clerk.com
- Get keys from Dashboard
- Add to `.env`:
  - `CLERK_SECRET_KEY=sk_...`
  - `CLERK_PUBLISHABLE_KEY=pk_...`
  - `CLERK_WEBHOOK_SECRET=whsec_...`

### 6. Cloudflare R2 (Storage)
- Create R2 bucket: https://dash.cloudflare.com
- Generate API tokens
- Add to `.env`:
  - `R2_ACCESS_KEY_ID=...`
  - `R2_SECRET_ACCESS_KEY=...`
  - `R2_BUCKET_NAME=confitalk-audio`
  - `R2_ENDPOINT=https://...r2.cloudflarestorage.com`

## Run the Server

```bash
# Development mode (with auto-reload)
uvicorn app.main:app --reload

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Server will start at: http://localhost:8000

## Test the API

### 1. Check Health
```bash
curl http://localhost:8000/health
```

### 2. View API Documentation
Open in browser:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 3. Test STT (requires authentication token)
```bash
curl -X POST http://localhost:8000/api/sessions/test-id/transcribe \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "audio=@test_audio.wav"
```

## Database Setup

Run SQL migrations from `/home/determ/Projects/ConfiTalk-Cloud/ARCHITECTURE.md`:

1. Open Supabase Dashboard > SQL Editor
2. Copy the database schema from ARCHITECTURE.md
3. Run the SQL to create tables
4. Enable Row Level Security policies

## Webhook Setup

### Clerk Webhook
1. Go to Clerk Dashboard > Webhooks
2. Add endpoint: `https://your-domain.com/api/webhooks/clerk`
3. Select events: `user.created`, `user.updated`
4. Copy signing secret to `.env` as `CLERK_WEBHOOK_SECRET`

## Docker Deployment

```bash
# Build image
docker build -t confitalk-backend .

# Run container
docker run -p 8000:8000 --env-file .env confitalk-backend
```

## Key Endpoints

### Public
- `GET /health` - Health check
- `POST /api/webhooks/clerk` - User sync webhook

### Student (requires student role)
- `GET /api/student/dashboard` - Dashboard
- `GET /api/student/progress` - Progress tracking
- `POST /api/sessions` - Create practice session
- `POST /api/sessions/{id}/transcribe` - Speech-to-text
- `POST /api/sessions/{id}/evaluate` - IELTS evaluation

### Teacher (requires teacher role)
- `GET /api/teacher/dashboard` - Teacher dashboard
- `POST /api/teacher/classes` - Create class
- `POST /api/teacher/curricula` - Create curriculum
- `GET /api/teacher/students/{id}` - View student progress

## Testing the Bilingual System

1. **Create a session**
```bash
POST /api/sessions
{
  "topic": "Describe your hometown",
  "ielts_part": 2
}
```

2. **Get brainstorming help** (will return bilingual response)
```bash
POST /api/sessions/{id}/brainstorm
{
  "topic": "My hometown",
  "thoughts": "I'm from Beijing",
  "level": "beginner",
  "native_language": "zh",
  "region": "east_asian"
}
```

Response will contain `[EN]` and `[L1]` markers:
```
[EN]Great start![/EN] [ZH]很好的开始！[/ZH] [EN]Tell me more about Beijing.[/EN]
```

3. **Synthesize speech** (will use bilingual TTS)
```bash
POST /api/sessions/{id}/synthesize
{
  "text": "[EN]Great job![/EN] [ZH]做得很好！[/ZH]",
  "native_language": "zh"
}
```

Returns MP3 audio with English and Chinese voices.

## Troubleshooting

### Import Errors
```bash
# Make sure you're in the backend directory
cd /home/determ/Projects/ConfiTalk-Cloud/backend

# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Database Connection Errors
- Check Supabase URL and keys in `.env`
- Verify Supabase project is running
- Check network connectivity

### Authentication Errors
- Verify Clerk secret key is correct
- Check JWT token format
- Ensure user exists in database (synced via webhook)

### API Service Errors
- Check API keys are valid
- Verify API quota/credits
- Check service status pages

## Development Tips

### Hot Reload
The `--reload` flag watches for file changes and automatically restarts the server.

### Logging
Check console output for detailed logs:
```python
logger.info(...)  # Info messages
logger.warning(...)  # Warnings
logger.error(...)  # Errors
```

### Database Queries
Use Supabase client directly:
```python
from app.core.database import get_db

db = get_db()
result = db.table("sessions").select("*").execute()
```

### Testing Services
Test individual services:
```python
from app.services.stt import get_stt

stt = get_stt()
result = await stt.transcribe(audio_bytes)
```

## Next Steps

1. Set up database tables in Supabase
2. Configure Clerk webhook
3. Test authentication flow
4. Test bilingual coaching system
5. Deploy to production (Railway/Render)

## Support

- Architecture: `/home/determ/Projects/ConfiTalk-Cloud/ARCHITECTURE.md`
- Full Documentation: `README.md`
- Implementation Details: `IMPLEMENTATION_SUMMARY.md`
