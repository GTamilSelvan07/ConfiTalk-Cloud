# ConfiTalk Cloud - Database Schema Diagram

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          ORGANIZATIONS TABLE                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │ id (PK, UUID)                                                         │  │
│  │ name (VARCHAR)                                                        │  │
│  │ slug (VARCHAR, UNIQUE)                                                │  │
│  │ plan (VARCHAR) - free | pro | enterprise                             │  │
│  │ settings (JSONB) - flexible org config                               │  │
│  │ created_at, updated_at (TIMESTAMPTZ)                                 │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │
                              │ organization_id (FK)
                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                             USERS TABLE                                      │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │ id (PK, UUID)                                                         │  │
│  │ clerk_id (VARCHAR, UNIQUE) - Clerk auth ID                           │  │
│  │ email (VARCHAR, UNIQUE)                                               │  │
│  │ full_name (VARCHAR)                                                   │  │
│  │ avatar_url (TEXT)                                                     │  │
│  │ role (VARCHAR) - student | teacher | admin                           │  │
│  │ organization_id (FK → organizations.id)                               │  │
│  │                                                                        │  │
│  │ -- Student-specific fields:                                           │  │
│  │ native_language (VARCHAR) - zh, ja, es, etc.                         │  │
│  │ proficiency_level (VARCHAR) - beginner | intermediate | advanced     │  │
│  │ cultural_region (VARCHAR) - east_asian, south_asian, etc.           │  │
│  │ coach_style (VARCHAR) - direct | supportive | academic | energetic   │  │
│  │                                                                        │  │
│  │ created_at, updated_at, last_active_at (TIMESTAMPTZ)                 │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└──────────┬────────────────────────────┬─────────────────────────────────────┘
           │                            │
           │ teacher_id (FK)            │ user_id (FK)
           ▼                            ▼
┌──────────────────────────────  ┌──────────────────────────────────────────┐
│      CLASSES TABLE             │      USER_PROGRESS TABLE                 │
│  ┌──────────────────────────┐  │  ┌────────────────────────────────────┐ │
│  │ id (PK, UUID)            │  │  │ id (PK, UUID)                      │ │
│  │ teacher_id (FK → users)  │  │  │ user_id (FK → users, UNIQUE)       │ │
│  │ organization_id (FK)     │  │  │ total_sessions (INTEGER)           │ │
│  │ name (VARCHAR)           │  │  │ total_practice_minutes (INTEGER)   │ │
│  │ description (TEXT)       │  │  │ current_streak_days (INTEGER)      │ │
│  │ settings (JSONB)         │  │  │ longest_streak_days (INTEGER)      │ │
│  │ created_at, updated_at   │  │  │ avg_overall_band (DECIMAL)         │ │
│  └──────────────────────────┘  │  │ avg_fluency_band (DECIMAL)         │ │
└──────────┬──────────────────────│  │ avg_lexical_band (DECIMAL)         │ │
           │                      │  │ avg_grammar_band (DECIMAL)         │ │
           │ class_id (FK)        │  │ avg_pronunciation_band (DECIMAL)   │ │
           ▼                      │  │ band_history (JSONB)               │ │
┌──────────────────────────────  │  │ topic_history (JSONB)              │ │
│  CLASS_ENROLLMENTS TABLE       │  │ achievements (JSONB)               │ │
│  ┌──────────────────────────┐  │  │ updated_at (TIMESTAMPTZ)           │ │
│  │ id (PK, UUID)            │  │  └────────────────────────────────────┘ │
│  │ class_id (FK → classes)  │  └──────────────────────────────────────────┘
│  │ student_id (FK → users)  │
│  │ enrolled_at (TIMESTAMPTZ)│
│  │ status (VARCHAR)         │      ┌────────────────────────────────────┐
│  │   - active | inactive    │      │      SESSIONS TABLE                │
│  └──────────────────────────┘      │  ┌──────────────────────────────┐ │
└─────────────────────────────────   │  │ id (PK, UUID)                │ │
                                     │  │ user_id (FK → users)         │ │
                                     │  │ class_id (FK → classes)      │ │
           ┌─────────────────────────│  │ lesson_id (FK → lessons)     │ │
           │ creator_id (FK)         │  │ topic (VARCHAR)              │ │
           ▼                         │  │ ielts_part (INTEGER) 1|2|3   │ │
┌──────────────────────────────      │  │ status (VARCHAR)             │ │
│    CURRICULA TABLE                 │  │   - in_progress | completed  │ │
│  ┌──────────────────────────┐      │  │ started_at (TIMESTAMPTZ)     │ │
│  │ id (PK, UUID)            │      │  │ completed_at (TIMESTAMPTZ)   │ │
│  │ creator_id (FK → users)  │      │  │ duration_seconds (INTEGER)   │ │
│  │ organization_id (FK)     │      │  │ word_count (INTEGER)         │ │
│  │ title (VARCHAR)          │      │  │                              │ │
│  │ description (TEXT)       │      │  │ -- IELTS Evaluation:         │ │
│  │ is_public (BOOLEAN)      │      │  │ overall_band (DECIMAL 2,1)   │ │
│  │ settings (JSONB)         │      │  │ fluency_band (DECIMAL 2,1)   │ │
│  │ created_at, updated_at   │      │  │ lexical_band (DECIMAL 2,1)   │ │
│  └──────────────────────────┘      │  │ grammar_band (DECIMAL 2,1)   │ │
└──────────┬──────────────────────   │  │ pronunciation_band (...)     │ │
           │                         │  │ evaluation_method (VARCHAR)  │ │
           │ curriculum_id (FK)      │  │                              │ │
           ▼                         │  │ transcript (TEXT)            │ │
┌──────────────────────────────      │  │ audio_url (TEXT)             │ │
│  CURRICULUM_LESSONS TABLE          │  │ feedback (JSONB)             │ │
│  ┌──────────────────────────┐      │  │ report_url (TEXT)            │ │
│  │ id (PK, UUID)            │      │  │ metadata (JSONB)             │ │
│  │ curriculum_id (FK)       │      │  └──────────────────────────────┘ │
│  │ order_index (INTEGER)    │      └───────────┬──────────────────────────┘
│  │ title (VARCHAR)          │                  │
│  │ topic (VARCHAR)          │                  │ session_id (FK)
│  │ ielts_part (INTEGER)     │                  ▼
│  │ description (TEXT)       │      ┌────────────────────────────────────┐
│  │ instructions (TEXT)      │      │   SESSION_MESSAGES TABLE           │
│  │ duration_minutes (INT)   │      │  ┌──────────────────────────────┐ │
│  │ resources (JSONB)        │      │  │ id (PK, UUID)                │ │
│  │ created_at, updated_at   │      │  │ session_id (FK → sessions)   │ │
│  └──────────────────────────┘      │  │ role (VARCHAR)               │ │
└──────────┬──────────────────────   │  │   - user | assistant | sys   │ │
           │                         │  │ content (TEXT)               │ │
           │                         │  │ audio_url (TEXT)             │ │
           │ curriculum_id (FK)      │  │ phase (VARCHAR)              │ │
           ▼                         │  │   - intro | brainstorm |     │ │
┌──────────────────────────────      │  │     learn | speak | feedback │ │
│ CURRICULUM_ASSIGNMENTS              │  │ created_at (TIMESTAMPTZ)     │ │
│  ┌──────────────────────────┐      │  └──────────────────────────────┘ │
│  │ id (PK, UUID)            │      └────────────────────────────────────┘
│  │ curriculum_id (FK)       │
│  │ class_id (FK → classes)  │
│  │ assigned_by (FK → users) │
│  │ due_date (TIMESTAMPTZ)   │
│  │ settings (JSONB)         │
│  │ created_at (TIMESTAMPTZ) │
│  └──────────────────────────┘
└─────────────────────────────────
```

## Table Relationships Summary

### One-to-Many Relationships

| Parent Table | Child Table | Relationship |
|--------------|-------------|--------------|
| organizations | users | Organization has many users |
| organizations | classes | Organization has many classes |
| organizations | curricula | Organization has many curricula |
| users (teacher) | classes | Teacher has many classes |
| users (creator) | curricula | Teacher creates many curricula |
| users (student) | sessions | Student has many sessions |
| users | user_progress | User has one progress record |
| classes | class_enrollments | Class has many enrollments |
| classes | sessions | Class has many sessions |
| classes | curriculum_assignments | Class has many assigned curricula |
| curricula | curriculum_lessons | Curriculum has many lessons |
| curricula | curriculum_assignments | Curriculum assigned to many classes |
| curriculum_lessons | sessions | Lesson practiced in many sessions |
| sessions | session_messages | Session has many messages |

### Many-to-Many Relationships

| Table A | Junction Table | Table B | Description |
|---------|----------------|---------|-------------|
| students (users) | class_enrollments | classes | Students enroll in classes |
| classes | curriculum_assignments | curricula | Curricula assigned to classes |

## Key Constraints

### Foreign Key Actions

```sql
-- CASCADE: Delete children when parent deleted
users.organization_id → organizations.id (SET NULL)
classes.teacher_id → users.id (CASCADE)
class_enrollments.class_id → classes.id (CASCADE)
class_enrollments.student_id → users.id (CASCADE)
curricula.creator_id → users.id (CASCADE)
curriculum_lessons.curriculum_id → curricula.id (CASCADE)
curriculum_assignments.curriculum_id → curricula.id (CASCADE)
curriculum_assignments.class_id → classes.id (CASCADE)
sessions.user_id → users.id (CASCADE)
sessions.class_id → classes.id (SET NULL)
sessions.lesson_id → curriculum_lessons.id (SET NULL)
session_messages.session_id → sessions.id (CASCADE)
user_progress.user_id → users.id (CASCADE)
```

### Unique Constraints

- `organizations.slug` - URL-friendly unique identifier
- `users.clerk_id` - One Clerk account per user
- `users.email` - One email per user
- `class_enrollments(class_id, student_id)` - Student can't enroll twice
- `curriculum_assignments(curriculum_id, class_id)` - Curriculum assigned once per class
- `user_progress.user_id` - One progress record per user

### Check Constraints

```sql
-- Enumerated values
organizations.plan IN ('free', 'pro', 'enterprise')
users.role IN ('student', 'teacher', 'admin')
users.proficiency_level IN ('beginner', 'intermediate', 'advanced')
users.cultural_region IN ('east_asian', 'south_asian', 'southeast_asian', ...)
users.coach_style IN ('direct', 'supportive', 'academic', 'energetic')
class_enrollments.status IN ('active', 'inactive', 'withdrawn')
curriculum_lessons.ielts_part IN (1, 2, 3)
sessions.status IN ('in_progress', 'completed', 'abandoned')
sessions.ielts_part IN (1, 2, 3)
session_messages.role IN ('user', 'assistant', 'system')
session_messages.phase IN ('intro', 'brainstorm', 'learn', 'speak', 'feedback')

-- Band scores (0-9 with 0.5 increments)
sessions.overall_band BETWEEN 0 AND 9
sessions.fluency_band BETWEEN 0 AND 9
sessions.lexical_band BETWEEN 0 AND 9
sessions.grammar_band BETWEEN 0 AND 9
sessions.pronunciation_band BETWEEN 0 AND 9
```

## JSONB Column Schemas

### organizations.settings
```json
{
  "max_teachers": 10,
  "max_students": 500,
  "features": ["analytics", "custom_curricula", "white_label"]
}
```

### classes.settings
```json
{
  "default_duration": 10,
  "target_band": 5.5,
  "schedule": "Mon/Wed/Fri 9:00 AM"
}
```

### curricula.settings
```json
{
  "level": "beginner-intermediate",
  "estimated_hours": 8,
  "tags": ["part1", "personal"]
}
```

### curriculum_lessons.resources
```json
[
  {
    "type": "pdf",
    "url": "/resources/part1-family.pdf",
    "title": "Common Family Questions"
  },
  {
    "type": "video",
    "url": "https://youtube.com/watch?v=example",
    "title": "Sample Answers"
  }
]
```

### sessions.feedback
```json
{
  "strengths": [
    "Clear pronunciation",
    "Good basic vocabulary"
  ],
  "weaknesses": [
    "Article usage (a/an/the)",
    "Subject-verb agreement"
  ],
  "suggestions": [
    "Practice articles with common nouns",
    "Use present simple correctly"
  ]
}
```

### sessions.metadata
```json
{
  "language_ratio": {
    "english": 60,
    "chinese": 40
  },
  "cultural_context": "east_asian",
  "topics_covered": ["family", "hometown"]
}
```

### user_progress.band_history
```json
[
  {
    "date": "2025-01-15T10:30:00Z",
    "overall_band": 5.5,
    "fluency_band": 5.5,
    "lexical_band": 5.5,
    "grammar_band": 5.0,
    "pronunciation_band": 6.0
  }
]
```

### user_progress.topic_history
```json
[
  {
    "topic": "Family and Hometown",
    "count": 5,
    "avg_band": 5.5
  },
  {
    "topic": "Technology",
    "count": 3,
    "avg_band": 6.0
  }
]
```

### user_progress.achievements
```json
[
  {
    "type": "streak",
    "title": "7 Day Streak",
    "earned_at": "2025-01-20T00:00:00Z"
  },
  {
    "type": "milestone",
    "title": "First Band 6.0",
    "earned_at": "2025-01-18T14:23:00Z"
  }
]
```

## Indexes Summary

### Primary Indexes (Automatically Created)
- All `id` columns (UUIDs)
- All `UNIQUE` constraints

### Secondary Indexes (Performance)

**Users**:
- `idx_users_clerk_id` on `clerk_id`
- `idx_users_organization` on `organization_id`
- `idx_users_role` on `role`
- `idx_users_email` on `email`

**Sessions**:
- `idx_sessions_user` on `user_id`
- `idx_sessions_class` on `class_id`
- `idx_sessions_lesson` on `lesson_id`
- `idx_sessions_status` on `status`
- `idx_sessions_started_at` on `started_at DESC`
- `idx_sessions_user_completed` on `(user_id, completed_at DESC)` WHERE `status = 'completed'`

**Session Messages**:
- `idx_session_messages_session` on `session_id`
- `idx_session_messages_created` on `(session_id, created_at)`

**Class Enrollments**:
- `idx_class_enrollments_student` on `student_id`
- `idx_class_enrollments_class` on `class_id`
- `idx_class_enrollments_status` on `status`

**Classes**:
- `idx_classes_teacher` on `teacher_id`
- `idx_classes_organization` on `organization_id`

**Curricula**:
- `idx_curricula_creator` on `creator_id`
- `idx_curricula_organization` on `organization_id`
- `idx_curricula_public` on `is_public`

**Curriculum Lessons**:
- `idx_curriculum_lessons_curriculum` on `curriculum_id`
- `idx_curriculum_lessons_order` on `(curriculum_id, order_index)`

**Curriculum Assignments**:
- `idx_curriculum_assignments_class` on `class_id`
- `idx_curriculum_assignments_curriculum` on `curriculum_id`
- `idx_curriculum_assignments_due_date` on `due_date`

**User Progress**:
- `idx_user_progress_user` on `user_id`

**Organizations**:
- `idx_organizations_slug` on `slug`
- `idx_organizations_plan` on `plan`

## Row Level Security (RLS) Access Matrix

| Table | Student | Teacher | Admin |
|-------|---------|---------|-------|
| organizations | Read own org | Read own org | Read all |
| users | Read self + RLS | Read self + class students | Read all |
| classes | Read enrolled | Read own + manage | Read all |
| class_enrollments | Read own | Manage own classes | Read all |
| curricula | Read public + assigned | Read own + manage | Read all |
| curriculum_lessons | Read accessible | Read own | Read all |
| curriculum_assignments | Read own classes | Manage own classes | Read all |
| sessions | Read/write own | Read class sessions | Read all |
| session_messages | Read/write own | Read class messages | Read all |
| user_progress | Read own | Read class students | Read all |

## Database Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `current_user_id()` | Get user UUID from JWT | Internal RLS |
| `current_user_clerk_id()` | Get Clerk ID from JWT | Internal RLS |
| `is_teacher()` | Check if current user is teacher | Internal RLS |
| `is_admin()` | Check if current user is admin | Internal RLS |
| `update_user_progress(user_id)` | Recalculate progress stats | Auto-trigger |
| `get_student_analytics(user_id)` | Get full student stats | API endpoint |
| `get_class_analytics(class_id)` | Get class-wide stats | API endpoint |
| `get_band_progression(user_id, days)` | Get band history chart data | API endpoint |
| `calculate_streak(user_id)` | Calculate practice streak | Auto-trigger |
| `get_ielts_topics()` | Get curated topic list | API endpoint |

## Triggers

| Trigger | Table | Purpose |
|---------|-------|---------|
| `set_*_updated_at` | Most tables | Auto-update `updated_at` timestamp |
| `update_progress_on_session_complete` | sessions | Update user_progress when session completes |
| `validate_user_role` | users | Validate role and student-specific fields |
| `create_user_progress` | users | Create progress record for new students |
| `update_user_activity` | sessions, messages | Update `last_active_at` |
| `validate_session_duration` | sessions | Auto-calculate and validate duration |
| `validate_band_scores` | sessions | Validate IELTS bands (0-9, 0.5 increments) |
| `prevent_duplicate_enrollment` | class_enrollments | Prevent duplicate enrollments |
| `validate_lesson_order` | curriculum_lessons | Ensure unique order_index |
| `validate_org_slug` | organizations | Validate slug format |
| `calculate_word_count` | sessions | Auto-calculate from transcript |
