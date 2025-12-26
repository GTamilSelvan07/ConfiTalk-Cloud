# ConfiTalk Cloud - Architecture & Technical Specification

## Executive Summary

ConfiTalk Cloud is a multi-tenant SaaS platform for IELTS speaking preparation with **adaptive bilingual coaching**. This document outlines the architecture for transforming the local ConfiTalk application into a scalable cloud platform with Teacher and Student portals.

---

## Market Research & Competitive Analysis

### Direct Competitors

| Platform | Pricing | Key Features | Weaknesses |
|----------|---------|--------------|------------|
| **ELSA Speak** | $11.99/mo - $74.99/yr | AI pronunciation feedback, 25M+ users, IELTS prep | No bilingual coaching, no teacher portal |
| **Cambly** | ~$24/mo+ | Live native tutors, 24/7 availability | Expensive, no AI automation |
| **Duolingo** | Free - $30/mo (Max) | Gamification, AI video calls (Lily) | Not IELTS-focused, generic curriculum |
| **IELTS Test Pro** | Varies | All 4 test sections, AI speaking tool | Basic UI, limited personalization |
| **TalkPal** | ~$10/mo | AI conversation partner, unlimited practice | No IELTS scoring, no cultural context |
| **Praktika** | ~$15/mo | 3D AI avatars, realistic interactions | No teacher/curriculum management |

### Market Opportunity

- **Market Size**: $6.34B (2024) → $24.39B (2033) at 16.15% CAGR
- **Gap**: No platform combines ALL of:
  1. Official IELTS 4-criteria evaluation
  2. Adaptive bilingual coaching
  3. Cultural intelligence (L1 interference patterns)
  4. Teacher-managed curriculum
  5. B2B/B2C dual model

---

## ConfiTalk Cloud USPs (Unique Selling Points)

### 1. Adaptive Bilingual Coaching (CORE DIFFERENTIATOR)
- Dynamic English/L1 ratio based on proficiency level
- Reduces anxiety for beginners while maintaining immersion
- Cultural context in explanations and examples

### 2. Official IELTS Band Scoring
- 4-criteria evaluation (Fluency, Lexical, Grammar, Pronunciation)
- Band 1-9 with 0.5 increments
- Evidence-based feedback with specific quotes

### 3. Cultural Intelligence Engine
- 10+ regional profiles with L1 interference patterns
- Culturally relevant topic prompts
- Coaching style adaptation

### 4. Teacher Portal (B2B Differentiator)
- Create and assign custom curricula
- Monitor student progress in real-time
- Class management and analytics
- White-label options for institutions

### 5. Student Progress Tracking
- Session history with recordings
- Band score progression charts
- Personalized improvement paths
- Spaced repetition for weak areas

---

## Recommended Tech Stack

### Cloud APIs (Cost-Optimized Selection)

#### Speech-to-Text: **Deepgram Nova-3**
- **Why**: Best price-performance ($0.0036-0.0077/min vs AssemblyAI $0.0045/min)
- **Latency**: 300ms P50 (matches AssemblyAI)
- **Accuracy**: 6.84% WER (competitive)
- **Multilingual**: 36 languages
- **Free Tier**: $200 credit

#### Text-to-Speech: **Microsoft Azure TTS**
- **Why**: $16/million characters (same as Google) + better voice quality
- **Free Tier**: $200 credit + 500K chars/month free
- **Languages**: 400+ voices, 140+ languages
- **Bilingual**: Excellent multi-language support in same audio

#### LLM: **Gemini 2.5 Flash** (Primary) + **Groq Llama** (Fallback)
- **Gemini 2.5 Flash**: $0.15/1M input, $0.60/1M output (best value)
- **Groq Llama**: 50% cheaper batch processing, ultra-fast inference
- **Why not OpenAI**: 10x more expensive for similar quality
- **Free Tier**: Gemini offers generous free tier

### API Cost Estimate (Per Student Per Month)

| Service | Usage Estimate | Cost |
|---------|---------------|------|
| STT (Deepgram) | 30 min/month | $0.11-$0.23 |
| TTS (Azure) | 50K chars/month | $0.80 |
| LLM (Gemini Flash) | 100K tokens/month | $0.075 |
| **Total** | - | **~$1.00-1.50/student/month** |

### Database: **Supabase**
- **Why**:
  - PostgreSQL with Row Level Security (RLS)
  - Built-in Auth (backup to Clerk)
  - Real-time subscriptions
  - 50K MAU free tier
  - $25/month Pro tier
  - Self-host escape hatch

### Authentication: **Clerk**
- **Why**:
  - Fastest implementation (1-3 days)
  - Pre-built UI components
  - 10K MAU free tier
  - Organizations/Teams support
  - Bot protection included

### Frontend: **Next.js 15 (App Router)**
- **Why**:
  - Server-side rendering for SEO
  - React Server Components
  - Built-in API routes
  - Vercel deployment optimized
  - File-based routing

### Backend: **FastAPI** (Keep from original)
- **Why**:
  - Async native (handles audio processing)
  - OpenAPI documentation
  - Type hints with Pydantic
  - Existing codebase familiarity

### Hosting

| Service | Purpose | Cost |
|---------|---------|------|
| **Vercel** | Frontend hosting | Free - $20/mo |
| **Railway/Render** | Backend API | $5-20/mo |
| **Supabase** | Database + Auth | Free - $25/mo |
| **Cloudflare R2** | Audio storage | $0.015/GB |

### Total Infrastructure Cost: ~$50-100/month baseline

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND (Next.js 15)                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐      │
│  │   Public Pages   │  │  Student Portal  │  │  Teacher Portal  │      │
│  │  - Landing       │  │  - Dashboard     │  │  - Dashboard     │      │
│  │  - Pricing       │  │  - Practice      │  │  - Classes       │      │
│  │  - Login/Signup  │  │  - Progress      │  │  - Curriculum    │      │
│  │                  │  │  - History       │  │  - Analytics     │      │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘      │
│                                  │                                      │
│                           [Clerk Auth]                                  │
└──────────────────────────────────┼──────────────────────────────────────┘
                                   │
                           ┌───────┴───────┐
                           │   API Gateway  │
                           │  (Next.js API) │
                           └───────┬───────┘
                                   │
┌──────────────────────────────────┼──────────────────────────────────────┐
│                        BACKEND (FastAPI)                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │     STT     │  │     TTS     │  │     LLM     │  │    IELTS    │    │
│  │  (Deepgram) │  │   (Azure)   │  │  (Gemini)   │  │  Evaluator  │    │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘    │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    Business Logic Layer                          │    │
│  │  - Session Management    - Curriculum Engine                     │    │
│  │  - Bilingual Coaching    - Progress Tracking                     │    │
│  │  - Cultural Context      - Analytics                             │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────┼──────────────────────────────────────┘
                                   │
┌──────────────────────────────────┼──────────────────────────────────────┐
│                        DATA LAYER                                        │
│  ┌─────────────────────┐    ┌─────────────────────┐                     │
│  │     Supabase        │    │   Cloudflare R2     │                     │
│  │  - PostgreSQL       │    │   - Audio Files     │                     │
│  │  - Row Level Sec    │    │   - Reports         │                     │
│  │  - Real-time        │    │   - Curriculum PDFs │                     │
│  └─────────────────────┘    └─────────────────────┘                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Database Schema (PostgreSQL/Supabase)

### Core Tables

```sql
-- Organizations (Schools, Companies)
CREATE TABLE organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  slug VARCHAR(100) UNIQUE NOT NULL,
  plan VARCHAR(50) DEFAULT 'free', -- free, pro, enterprise
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Users (Both Teachers and Students)
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  clerk_id VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  full_name VARCHAR(255),
  avatar_url TEXT,
  role VARCHAR(50) NOT NULL, -- 'student', 'teacher', 'admin'
  organization_id UUID REFERENCES organizations(id),
  -- Student-specific
  native_language VARCHAR(10),
  proficiency_level VARCHAR(20), -- beginner, intermediate, advanced
  cultural_region VARCHAR(50),
  coach_style VARCHAR(50),
  -- Metadata
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  last_active_at TIMESTAMPTZ
);

-- Classes (Teacher-managed groups)
CREATE TABLE classes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  teacher_id UUID REFERENCES users(id) NOT NULL,
  organization_id UUID REFERENCES organizations(id),
  name VARCHAR(255) NOT NULL,
  description TEXT,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Class Enrollments
CREATE TABLE class_enrollments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id UUID REFERENCES classes(id) ON DELETE CASCADE,
  student_id UUID REFERENCES users(id) ON DELETE CASCADE,
  enrolled_at TIMESTAMPTZ DEFAULT NOW(),
  status VARCHAR(50) DEFAULT 'active',
  UNIQUE(class_id, student_id)
);

-- Curricula (Lesson Plans)
CREATE TABLE curricula (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id UUID REFERENCES users(id) NOT NULL,
  organization_id UUID REFERENCES organizations(id),
  title VARCHAR(255) NOT NULL,
  description TEXT,
  is_public BOOLEAN DEFAULT FALSE,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Curriculum Lessons
CREATE TABLE curriculum_lessons (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  curriculum_id UUID REFERENCES curricula(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  title VARCHAR(255) NOT NULL,
  topic VARCHAR(255),
  ielts_part INTEGER, -- 1, 2, or 3
  description TEXT,
  instructions TEXT,
  duration_minutes INTEGER DEFAULT 10,
  resources JSONB DEFAULT '[]', -- [{type, url, title}]
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Curriculum Assignments
CREATE TABLE curriculum_assignments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  curriculum_id UUID REFERENCES curricula(id) ON DELETE CASCADE,
  class_id UUID REFERENCES classes(id) ON DELETE CASCADE,
  assigned_by UUID REFERENCES users(id),
  due_date TIMESTAMPTZ,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(curriculum_id, class_id)
);

-- Practice Sessions
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) NOT NULL,
  class_id UUID REFERENCES classes(id), -- optional
  lesson_id UUID REFERENCES curriculum_lessons(id), -- optional
  topic VARCHAR(255) NOT NULL,
  ielts_part INTEGER,
  status VARCHAR(50) DEFAULT 'in_progress', -- in_progress, completed, abandoned
  started_at TIMESTAMPTZ DEFAULT NOW(),
  completed_at TIMESTAMPTZ,
  duration_seconds INTEGER,
  word_count INTEGER,
  -- Evaluation
  overall_band DECIMAL(2,1),
  fluency_band DECIMAL(2,1),
  lexical_band DECIMAL(2,1),
  grammar_band DECIMAL(2,1),
  pronunciation_band DECIMAL(2,1),
  evaluation_method VARCHAR(50), -- heuristic, llm_enhanced
  -- Content
  transcript TEXT,
  audio_url TEXT,
  feedback JSONB,
  report_url TEXT,
  -- Metadata
  metadata JSONB DEFAULT '{}'
);

-- Session Messages (Conversation History)
CREATE TABLE session_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
  role VARCHAR(50) NOT NULL, -- 'user', 'assistant', 'system'
  content TEXT NOT NULL,
  audio_url TEXT,
  phase VARCHAR(50), -- intro, brainstorm, learn, speak, feedback
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Progress Tracking
CREATE TABLE user_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) NOT NULL,
  -- Aggregate stats
  total_sessions INTEGER DEFAULT 0,
  total_practice_minutes INTEGER DEFAULT 0,
  current_streak_days INTEGER DEFAULT 0,
  longest_streak_days INTEGER DEFAULT 0,
  -- Band progress (rolling averages)
  avg_overall_band DECIMAL(2,1),
  avg_fluency_band DECIMAL(2,1),
  avg_lexical_band DECIMAL(2,1),
  avg_grammar_band DECIMAL(2,1),
  avg_pronunciation_band DECIMAL(2,1),
  -- Detailed history
  band_history JSONB DEFAULT '[]', -- [{date, bands}]
  topic_history JSONB DEFAULT '[]',
  -- Achievements
  achievements JSONB DEFAULT '[]',
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id)
);

-- Indexes
CREATE INDEX idx_users_clerk_id ON users(clerk_id);
CREATE INDEX idx_users_organization ON users(organization_id);
CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_class ON sessions(class_id);
CREATE INDEX idx_session_messages_session ON session_messages(session_id);
CREATE INDEX idx_class_enrollments_student ON class_enrollments(student_id);
CREATE INDEX idx_curriculum_lessons_curriculum ON curriculum_lessons(curriculum_id);
```

### Row Level Security (RLS) Policies

```sql
-- Enable RLS
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE classes ENABLE ROW LEVEL SECURITY;
-- ... (enable for all tables)

-- Users can read their own data
CREATE POLICY "Users can read own data" ON users
  FOR SELECT USING (clerk_id = current_user_clerk_id());

-- Teachers can read students in their classes
CREATE POLICY "Teachers can read class students" ON users
  FOR SELECT USING (
    EXISTS (
      SELECT 1 FROM class_enrollments ce
      JOIN classes c ON ce.class_id = c.id
      WHERE ce.student_id = users.id
      AND c.teacher_id = current_user_id()
    )
  );

-- Students can only see their own sessions
CREATE POLICY "Students own sessions" ON sessions
  FOR ALL USING (user_id = current_user_id());

-- Teachers can see sessions from their classes
CREATE POLICY "Teachers class sessions" ON sessions
  FOR SELECT USING (
    EXISTS (
      SELECT 1 FROM classes c
      WHERE c.id = sessions.class_id
      AND c.teacher_id = current_user_id()
    )
  );
```

---

## API Endpoints

### Authentication (via Clerk webhook)
```
POST /api/webhooks/clerk     # Sync user data
```

### Student APIs
```
GET  /api/student/dashboard           # Dashboard stats
GET  /api/student/sessions            # Session history
POST /api/student/sessions            # Start new session
GET  /api/student/sessions/:id        # Session details
POST /api/student/sessions/:id/transcribe  # STT
POST /api/student/sessions/:id/synthesize  # TTS
POST /api/student/sessions/:id/brainstorm  # Brainstorm phase
POST /api/student/sessions/:id/phrases     # Learn phrases
POST /api/student/sessions/:id/feedback    # Get feedback
POST /api/student/sessions/:id/evaluate    # IELTS evaluation
GET  /api/student/progress            # Progress tracking
GET  /api/student/classes             # Enrolled classes
GET  /api/student/assignments         # Due assignments
```

### Teacher APIs
```
GET  /api/teacher/dashboard           # Teacher dashboard
GET  /api/teacher/classes             # All classes
POST /api/teacher/classes             # Create class
GET  /api/teacher/classes/:id         # Class details
PUT  /api/teacher/classes/:id         # Update class
DELETE /api/teacher/classes/:id       # Delete class
POST /api/teacher/classes/:id/students     # Add student
DELETE /api/teacher/classes/:id/students/:studentId
GET  /api/teacher/classes/:id/analytics    # Class analytics
GET  /api/teacher/curricula           # All curricula
POST /api/teacher/curricula           # Create curriculum
GET  /api/teacher/curricula/:id       # Curriculum details
PUT  /api/teacher/curricula/:id       # Update curriculum
POST /api/teacher/curricula/:id/lessons    # Add lesson
POST /api/teacher/curricula/:id/assign     # Assign to class
GET  /api/teacher/students/:id        # Student progress
```

### Admin APIs
```
GET  /api/admin/organizations         # All organizations
POST /api/admin/organizations         # Create organization
GET  /api/admin/analytics             # Platform analytics
```

---

## Deployment Configuration

### Environment Variables

```env
# Clerk
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_...
CLERK_SECRET_KEY=sk_...
CLERK_WEBHOOK_SECRET=whsec_...

# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ...

# Deepgram (STT)
DEEPGRAM_API_KEY=...

# Azure TTS
AZURE_SPEECH_KEY=...
AZURE_SPEECH_REGION=eastus

# Gemini LLM
GOOGLE_AI_API_KEY=...

# Groq (Fallback)
GROQ_API_KEY=...

# Cloudflare R2
R2_ACCESS_KEY_ID=...
R2_SECRET_ACCESS_KEY=...
R2_BUCKET_NAME=confitalk-audio
R2_ENDPOINT=https://xxx.r2.cloudflarestorage.com

# App
NEXT_PUBLIC_APP_URL=https://confitalk.app
NODE_ENV=production
```

### Docker Compose (Development)

```yaml
version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=development
    volumes:
      - ./frontend:/app
      - /app/node_modules
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - ENV=development
    volumes:
      - ./backend:/app
    depends_on:
      - db

  db:
    image: supabase/postgres:15.1.0.117
    ports:
      - "5432:5432"
    environment:
      POSTGRES_PASSWORD: postgres
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

---

## Pricing Model (Business)

### Student Plans

| Plan | Price | Features |
|------|-------|----------|
| **Free** | $0 | 3 sessions/month, basic feedback |
| **Basic** | $9.99/mo | 20 sessions/month, IELTS scoring |
| **Pro** | $19.99/mo | Unlimited sessions, full analytics, priority support |

### Teacher/Institution Plans

| Plan | Price | Features |
|------|-------|----------|
| **Teacher Starter** | $29/mo | 1 teacher, 30 students, 3 curricula |
| **School** | $199/mo | 10 teachers, 500 students, unlimited curricula |
| **Enterprise** | Custom | White-label, API access, SLA |

---

## Implementation Roadmap

### Phase 1: Core Platform (MVP)
1. Authentication (Clerk + Supabase)
2. Student dashboard
3. Basic session flow (original ConfiTalk features)
4. Cloud API integrations (Deepgram, Azure, Gemini)

### Phase 2: Teacher Portal
1. Class management
2. Curriculum builder
3. Student progress monitoring
4. Analytics dashboard

### Phase 3: Advanced Features
1. Real-time collaboration
2. Video session recording
3. Mobile app (React Native)
4. White-label options

### Phase 4: Scale
1. Multi-region deployment
2. Enterprise SSO
3. API marketplace
4. AI improvements (voice cloning, adaptive difficulty)

---

## File Structure

```
ConfiTalk-Cloud/
├── frontend/                    # Next.js 15 App
│   ├── app/
│   │   ├── (auth)/             # Auth pages
│   │   │   ├── sign-in/
│   │   │   └── sign-up/
│   │   ├── (dashboard)/        # Protected routes
│   │   │   ├── student/
│   │   │   │   ├── page.tsx    # Student dashboard
│   │   │   │   ├── practice/
│   │   │   │   ├── progress/
│   │   │   │   └── history/
│   │   │   └── teacher/
│   │   │       ├── page.tsx    # Teacher dashboard
│   │   │       ├── classes/
│   │   │       ├── curricula/
│   │   │       └── analytics/
│   │   ├── api/                # API routes
│   │   ├── layout.tsx
│   │   └── page.tsx            # Landing page
│   ├── components/
│   │   ├── ui/                 # Shadcn/ui components
│   │   ├── student/
│   │   ├── teacher/
│   │   └── shared/
│   ├── lib/
│   │   ├── supabase/
│   │   ├── clerk/
│   │   └── utils/
│   ├── hooks/
│   ├── types/
│   └── styles/
├── backend/                     # FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── student.py
│   │   │   │   ├── teacher.py
│   │   │   │   ├── session.py
│   │   │   │   └── webhooks.py
│   │   │   └── deps.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── services/
│   │   │   ├── stt.py          # Deepgram integration
│   │   │   ├── tts.py          # Azure TTS integration
│   │   │   ├── llm.py          # Gemini integration
│   │   │   ├── ielts.py        # IELTS evaluator
│   │   │   └── storage.py      # R2 integration
│   │   ├── models/
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── supabase/
│   ├── migrations/
│   └── seed.sql
├── docker-compose.yml
├── .env.example
├── ARCHITECTURE.md
└── README.md
```

---

## Sources

### API Pricing Research
- [Gemini API Pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [AssemblyAI Pricing](https://www.assemblyai.com/pricing)
- [Deepgram STT Pricing Comparison](https://deepgram.com/learn/speech-to-text-api-pricing-breakdown-2025)
- [ElevenLabs vs Azure TTS](https://aloa.co/ai/comparisons/ai-voice-comparison/elevenlabs-vs-azure-speech/)
- [Groq Pricing](https://groq.com/pricing)

### Database & Auth
- [Supabase vs PlanetScale](https://www.leanware.co/insights/supabase-vs-planetscale)
- [Clerk vs Auth0 vs Supabase Auth](https://medium.com/@sagarsangwan/next-js-authentication-showdown-nextauth-free-databases-vs-clerk-vs-auth0-in-2025-e40b3e8b0c45)

### Competitors
- [ELSA Speak Pricing](https://www.saasworthy.com/product/elsa-speak/pricing)
- [Top IELTS Speaking Apps 2025](https://ielts-testpro.com/speaking-tips/10-best-ielts-speaking-apps/)
- [Language Learning Market](https://straitsresearch.com/report/language-learning-apps-market)
