-- =====================================================
-- ConfiTalk Cloud - Initial Database Schema
-- =====================================================
-- This migration creates all core tables for the ConfiTalk Cloud platform
-- with proper constraints, indexes, and default values.

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- Organizations Table
-- =====================================================
CREATE TABLE organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) NOT NULL,
  slug VARCHAR(100) UNIQUE NOT NULL,
  plan VARCHAR(50) DEFAULT 'free' CHECK (plan IN ('free', 'pro', 'enterprise')),
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE organizations IS 'Schools, companies, and institutions';
COMMENT ON COLUMN organizations.plan IS 'Subscription tier: free, pro, enterprise';
COMMENT ON COLUMN organizations.settings IS 'Flexible org-level config (branding, limits, etc.)';

-- =====================================================
-- Users Table (Students, Teachers, Admins)
-- =====================================================
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  clerk_id VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  full_name VARCHAR(255),
  avatar_url TEXT,
  role VARCHAR(50) NOT NULL CHECK (role IN ('student', 'teacher', 'admin')),
  organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,

  -- Student-specific fields
  native_language VARCHAR(10),
  proficiency_level VARCHAR(20) CHECK (proficiency_level IN ('beginner', 'intermediate', 'advanced')),
  cultural_region VARCHAR(50) CHECK (cultural_region IN (
    'east_asian', 'south_asian', 'southeast_asian', 'middle_eastern',
    'latin_american', 'european', 'african', 'other'
  )),
  coach_style VARCHAR(50) CHECK (coach_style IN ('direct', 'supportive', 'academic', 'energetic')),

  -- Metadata
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  last_active_at TIMESTAMPTZ
);

COMMENT ON TABLE users IS 'All platform users (students, teachers, admins)';
COMMENT ON COLUMN users.clerk_id IS 'Clerk authentication ID';
COMMENT ON COLUMN users.native_language IS 'ISO 639-1 language code (zh, ja, es, etc.)';
COMMENT ON COLUMN users.cultural_region IS 'Geographic/cultural region for coaching context';
COMMENT ON COLUMN users.coach_style IS 'Preferred coaching personality';

-- =====================================================
-- Classes Table (Teacher-managed groups)
-- =====================================================
CREATE TABLE classes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  teacher_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE classes IS 'Teacher-managed student groups';
COMMENT ON COLUMN classes.settings IS 'Class-specific config (default_duration, difficulty, etc.)';

-- =====================================================
-- Class Enrollments (Student-Class relationship)
-- =====================================================
CREATE TABLE class_enrollments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id UUID REFERENCES classes(id) ON DELETE CASCADE NOT NULL,
  student_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  enrolled_at TIMESTAMPTZ DEFAULT NOW(),
  status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'withdrawn')),
  UNIQUE(class_id, student_id)
);

COMMENT ON TABLE class_enrollments IS 'Many-to-many relationship between students and classes';

-- =====================================================
-- Curricula Table (Lesson Plans)
-- =====================================================
CREATE TABLE curricula (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  is_public BOOLEAN DEFAULT FALSE,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE curricula IS 'Teacher-created lesson plans and course structures';
COMMENT ON COLUMN curricula.is_public IS 'If true, visible to all users in the platform';
COMMENT ON COLUMN curricula.settings IS 'Curriculum metadata (level, tags, estimated_hours, etc.)';

-- =====================================================
-- Curriculum Lessons
-- =====================================================
CREATE TABLE curriculum_lessons (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  curriculum_id UUID REFERENCES curricula(id) ON DELETE CASCADE NOT NULL,
  order_index INTEGER NOT NULL,
  title VARCHAR(255) NOT NULL,
  topic VARCHAR(255),
  ielts_part INTEGER CHECK (ielts_part IN (1, 2, 3)),
  description TEXT,
  instructions TEXT,
  duration_minutes INTEGER DEFAULT 10,
  resources JSONB DEFAULT '[]',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE curriculum_lessons IS 'Individual lessons within a curriculum';
COMMENT ON COLUMN curriculum_lessons.order_index IS 'Lesson sequence order (0-indexed)';
COMMENT ON COLUMN curriculum_lessons.ielts_part IS 'IELTS Speaking test part (1=intro, 2=long turn, 3=discussion)';
COMMENT ON COLUMN curriculum_lessons.resources IS 'JSON array of {type, url, title} for PDFs, videos, etc.';

-- =====================================================
-- Curriculum Assignments (Curriculum -> Class)
-- =====================================================
CREATE TABLE curriculum_assignments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  curriculum_id UUID REFERENCES curricula(id) ON DELETE CASCADE NOT NULL,
  class_id UUID REFERENCES classes(id) ON DELETE CASCADE NOT NULL,
  assigned_by UUID REFERENCES users(id) ON DELETE SET NULL,
  due_date TIMESTAMPTZ,
  settings JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(curriculum_id, class_id)
);

COMMENT ON TABLE curriculum_assignments IS 'Assigns curricula to classes with optional due dates';
COMMENT ON COLUMN curriculum_assignments.settings IS 'Assignment-specific config (auto_grade, required, etc.)';

-- =====================================================
-- Sessions Table (Practice Sessions)
-- =====================================================
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  class_id UUID REFERENCES classes(id) ON DELETE SET NULL,
  lesson_id UUID REFERENCES curriculum_lessons(id) ON DELETE SET NULL,
  topic VARCHAR(255) NOT NULL,
  ielts_part INTEGER CHECK (ielts_part IN (1, 2, 3)),
  status VARCHAR(50) DEFAULT 'in_progress' CHECK (status IN ('in_progress', 'completed', 'abandoned')),
  started_at TIMESTAMPTZ DEFAULT NOW(),
  completed_at TIMESTAMPTZ,
  duration_seconds INTEGER,
  word_count INTEGER,

  -- IELTS Evaluation (4 criteria)
  overall_band DECIMAL(2,1) CHECK (overall_band >= 0 AND overall_band <= 9),
  fluency_band DECIMAL(2,1) CHECK (fluency_band >= 0 AND fluency_band <= 9),
  lexical_band DECIMAL(2,1) CHECK (lexical_band >= 0 AND lexical_band <= 9),
  grammar_band DECIMAL(2,1) CHECK (grammar_band >= 0 AND grammar_band <= 9),
  pronunciation_band DECIMAL(2,1) CHECK (pronunciation_band >= 0 AND pronunciation_band <= 9),
  evaluation_method VARCHAR(50) DEFAULT 'heuristic' CHECK (evaluation_method IN ('heuristic', 'llm_enhanced')),

  -- Content
  transcript TEXT,
  audio_url TEXT,
  feedback JSONB,
  report_url TEXT,

  -- Metadata
  metadata JSONB DEFAULT '{}'
);

COMMENT ON TABLE sessions IS 'Individual speaking practice sessions';
COMMENT ON COLUMN sessions.status IS 'Session state: in_progress, completed, abandoned';
COMMENT ON COLUMN sessions.overall_band IS 'Overall IELTS band (average of 4 criteria)';
COMMENT ON COLUMN sessions.fluency_band IS 'Fluency and Coherence band (1-9 with 0.5 increments)';
COMMENT ON COLUMN sessions.lexical_band IS 'Lexical Resource band (vocabulary range)';
COMMENT ON COLUMN sessions.grammar_band IS 'Grammatical Range and Accuracy band';
COMMENT ON COLUMN sessions.pronunciation_band IS 'Pronunciation band (clarity, stress, intonation)';
COMMENT ON COLUMN sessions.evaluation_method IS 'heuristic=rule-based, llm_enhanced=LLM analysis';
COMMENT ON COLUMN sessions.feedback IS 'Structured IELTS feedback with strengths, weaknesses, suggestions';
COMMENT ON COLUMN sessions.metadata IS 'Additional session data (language_ratio, cultural_context, etc.)';

-- =====================================================
-- Session Messages (Conversation History)
-- =====================================================
CREATE TABLE session_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID REFERENCES sessions(id) ON DELETE CASCADE NOT NULL,
  role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
  content TEXT NOT NULL,
  audio_url TEXT,
  phase VARCHAR(50) CHECK (phase IN ('intro', 'brainstorm', 'learn', 'speak', 'feedback')),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE session_messages IS 'Message history for each session (student + AI coach conversation)';
COMMENT ON COLUMN session_messages.role IS 'Message author: user (student), assistant (AI), system (notifications)';
COMMENT ON COLUMN session_messages.phase IS 'Session phase when message was sent';
COMMENT ON COLUMN session_messages.audio_url IS 'URL to audio file if message has voice component';

-- =====================================================
-- User Progress Table (Aggregate statistics)
-- =====================================================
CREATE TABLE user_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE CASCADE NOT NULL UNIQUE,

  -- Aggregate stats
  total_sessions INTEGER DEFAULT 0,
  total_practice_minutes INTEGER DEFAULT 0,
  current_streak_days INTEGER DEFAULT 0,
  longest_streak_days INTEGER DEFAULT 0,

  -- Band progress (rolling averages of last 10 sessions)
  avg_overall_band DECIMAL(2,1),
  avg_fluency_band DECIMAL(2,1),
  avg_lexical_band DECIMAL(2,1),
  avg_grammar_band DECIMAL(2,1),
  avg_pronunciation_band DECIMAL(2,1),

  -- Historical data
  band_history JSONB DEFAULT '[]',
  topic_history JSONB DEFAULT '[]',

  -- Gamification
  achievements JSONB DEFAULT '[]',

  updated_at TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE user_progress IS 'Aggregate progress statistics per user';
COMMENT ON COLUMN user_progress.band_history IS 'Array of {date, overall_band, fluency, lexical, grammar, pronunciation}';
COMMENT ON COLUMN user_progress.topic_history IS 'Array of {topic, count, avg_band}';
COMMENT ON COLUMN user_progress.achievements IS 'Array of {type, title, earned_at} for badges/milestones';

-- =====================================================
-- Indexes for Performance
-- =====================================================

-- User lookups
CREATE INDEX idx_users_clerk_id ON users(clerk_id);
CREATE INDEX idx_users_organization ON users(organization_id);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_email ON users(email);

-- Session queries
CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_class ON sessions(class_id);
CREATE INDEX idx_sessions_lesson ON sessions(lesson_id);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_sessions_started_at ON sessions(started_at DESC);
CREATE INDEX idx_sessions_user_completed ON sessions(user_id, completed_at DESC) WHERE status = 'completed';

-- Session messages
CREATE INDEX idx_session_messages_session ON session_messages(session_id);
CREATE INDEX idx_session_messages_created ON session_messages(session_id, created_at);

-- Class enrollments
CREATE INDEX idx_class_enrollments_student ON class_enrollments(student_id);
CREATE INDEX idx_class_enrollments_class ON class_enrollments(class_id);
CREATE INDEX idx_class_enrollments_status ON class_enrollments(status);

-- Classes
CREATE INDEX idx_classes_teacher ON classes(teacher_id);
CREATE INDEX idx_classes_organization ON classes(organization_id);

-- Curricula
CREATE INDEX idx_curricula_creator ON curricula(creator_id);
CREATE INDEX idx_curricula_organization ON curricula(organization_id);
CREATE INDEX idx_curricula_public ON curricula(is_public);

-- Curriculum lessons
CREATE INDEX idx_curriculum_lessons_curriculum ON curriculum_lessons(curriculum_id);
CREATE INDEX idx_curriculum_lessons_order ON curriculum_lessons(curriculum_id, order_index);

-- Curriculum assignments
CREATE INDEX idx_curriculum_assignments_class ON curriculum_assignments(class_id);
CREATE INDEX idx_curriculum_assignments_curriculum ON curriculum_assignments(curriculum_id);
CREATE INDEX idx_curriculum_assignments_due_date ON curriculum_assignments(due_date);

-- User progress
CREATE INDEX idx_user_progress_user ON user_progress(user_id);

-- Organizations
CREATE INDEX idx_organizations_slug ON organizations(slug);
CREATE INDEX idx_organizations_plan ON organizations(plan);

-- =====================================================
-- Additional Constraints
-- =====================================================

-- Ensure teacher role for classes
ALTER TABLE classes ADD CONSTRAINT check_teacher_role
  CHECK (EXISTS (SELECT 1 FROM users WHERE users.id = teacher_id AND users.role = 'teacher'));

-- Ensure student role for enrollments
ALTER TABLE class_enrollments ADD CONSTRAINT check_student_role
  CHECK (EXISTS (SELECT 1 FROM users WHERE users.id = student_id AND users.role = 'student'));

-- =====================================================
-- Success message
-- =====================================================
DO $$
BEGIN
  RAISE NOTICE 'Initial schema created successfully!';
  RAISE NOTICE 'Tables: organizations, users, classes, class_enrollments, curricula, curriculum_lessons, curriculum_assignments, sessions, session_messages, user_progress';
END $$;
