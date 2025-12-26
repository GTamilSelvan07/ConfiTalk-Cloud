# ConfiTalk Cloud

**AI-Powered IELTS Speaking Coach with Adaptive Bilingual Coaching**

ConfiTalk Cloud is a multi-tenant SaaS platform that provides personalized IELTS speaking practice with cultural intelligence. Our unique adaptive bilingual coaching mixes English with the student's native language based on their proficiency level.

## Key Features

### For Students
- **Adaptive Bilingual Coaching**: Dynamic English/native language mix based on proficiency
- **Official IELTS Scoring**: 4-criteria evaluation (Fluency, Lexical, Grammar, Pronunciation)
- **Cultural Intelligence**: Coaching tailored to your cultural background and L1 challenges
- **Progress Tracking**: Visual band score progression and achievement system
- **Session History**: Review past sessions with recordings and feedback

### For Teachers
- **Class Management**: Create and manage student groups
- **Curriculum Builder**: Design custom lesson plans with IELTS topics
- **Student Analytics**: Monitor individual and class progress
- **Assignment System**: Assign curricula with due dates

### Core Technology
- **Speech-to-Text**: Deepgram Nova-3 (36 languages, 300ms latency)
- **Text-to-Speech**: Azure Neural TTS (140+ languages, bilingual synthesis)
- **LLM**: Google Gemini 2.5 Flash (cost-optimized)
- **Database**: Supabase (PostgreSQL with RLS)
- **Auth**: Clerk (10K MAU free)

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- Docker & Docker Compose
- API keys (see `.env.example`)

### Development Setup

1. **Clone and install:**
```bash
git clone https://github.com/your-org/confitalk-cloud.git
cd confitalk-cloud

# Install frontend dependencies
cd frontend && npm install && cd ..

# Install backend dependencies
cd backend && pip install -r requirements.txt && cd ..
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Start with Docker:**
```bash
docker-compose up -d
```

4. **Or run manually:**
```bash
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

5. **Access the app:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Database Setup

1. **Apply migrations:**
```bash
# With Supabase CLI
supabase db push

# Or manually
psql $DATABASE_URL -f supabase/migrations/00001_initial_schema.sql
psql $DATABASE_URL -f supabase/migrations/00002_rls_policies.sql
psql $DATABASE_URL -f supabase/migrations/00003_functions.sql
psql $DATABASE_URL -f supabase/migrations/00004_triggers.sql
```

2. **Seed sample data:**
```bash
psql $DATABASE_URL -f supabase/seed.sql
```

## Project Structure

```
ConfiTalk-Cloud/
├── frontend/                 # Next.js 15 App Router
│   ├── src/
│   │   ├── app/             # Pages and routes
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities and clients
│   │   └── hooks/           # Custom React hooks
│   └── ...
├── backend/                  # FastAPI Backend
│   ├── app/
│   │   ├── api/             # API routes
│   │   ├── core/            # Config, security, DB
│   │   ├── services/        # STT, TTS, LLM, IELTS
│   │   └── models/          # Pydantic schemas
│   └── ...
├── supabase/                 # Database migrations
│   ├── migrations/
│   └── seed.sql
├── docker-compose.yml
├── ARCHITECTURE.md          # Detailed architecture docs
└── README.md
```

## API Costs (Estimated)

| Service | Per Student/Month | Notes |
|---------|------------------|-------|
| Deepgram STT | $0.11-0.23 | 30 min transcription |
| Azure TTS | $0.80 | 50K characters |
| Gemini Flash | $0.075 | 100K tokens |
| **Total** | **~$1.00-1.50** | Per active student |

## Deployment

### Vercel + Railway (Recommended)

```bash
# Frontend to Vercel
cd frontend
vercel --prod

# Backend to Railway
cd backend
railway up
```

### Docker (Self-hosted)

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Environment Variables

See [`.env.example`](.env.example) for all required variables.

**Required services:**
- [Clerk](https://clerk.com) - Authentication
- [Supabase](https://supabase.com) - Database
- [Deepgram](https://deepgram.com) - Speech-to-text
- [Azure Speech](https://azure.microsoft.com/services/cognitive-services/speech-services/) - Text-to-speech
- [Google AI Studio](https://aistudio.google.com) - Gemini LLM

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## License

MIT License - see [LICENSE](LICENSE) for details.

## Support

- Documentation: [docs.confitalk.app](https://docs.confitalk.app)
- Issues: [GitHub Issues](https://github.com/your-org/confitalk-cloud/issues)
- Email: support@confitalk.app

---

Built with love for IELTS students worldwide.
