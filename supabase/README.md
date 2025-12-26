# ConfiTalk Cloud - Supabase Database

This directory contains all database migrations, seed data, and configuration for the ConfiTalk Cloud PostgreSQL database hosted on Supabase.

## Directory Structure

```
supabase/
├── migrations/
│   ├── 00001_initial_schema.sql      # Core tables and constraints
│   ├── 00002_rls_policies.sql        # Row Level Security policies
│   ├── 00003_functions.sql           # Database functions (analytics, progress)
│   └── 00004_triggers.sql            # Auto-update triggers
├── seed.sql                          # Sample data for development
├── config.toml                       # Supabase local development config
└── README.md                         # This file
```

## Database Schema Overview

### Core Tables

| Table | Purpose |
|-------|---------|
| `organizations` | Schools, companies, institutions |
| `users` | Students, teachers, admins with Clerk auth |
| `classes` | Teacher-managed student groups |
| `class_enrollments` | Student-class relationships |
| `curricula` | Teacher-created lesson plans |
| `curriculum_lessons` | Individual lessons within curricula |
| `curriculum_assignments` | Curricula assigned to classes |
| `sessions` | Individual speaking practice sessions |
| `session_messages` | Conversation history (student + AI coach) |
| `user_progress` | Aggregate statistics and band history |

### Key Features

- **UUID Primary Keys**: All tables use UUIDs for distributed system compatibility
- **JSONB Columns**: Flexible storage for settings, metadata, and structured data
- **Row Level Security (RLS)**: Multi-tenant data isolation
- **Automatic Triggers**: Auto-update `updated_at`, `user_progress`, and streaks
- **Advanced Functions**: Analytics, progress tracking, band progression
- **Full-text Search**: Indexed for common query patterns

## Setup Instructions

### Prerequisites

- [Supabase CLI](https://supabase.com/docs/guides/cli) installed
- PostgreSQL 15+
- Node.js 18+ (for Supabase functions)

### Local Development

1. **Install Supabase CLI**:
```bash
npm install -g supabase
```

2. **Initialize Supabase** (if not already done):
```bash
cd /home/determ/Projects/ConfiTalk-Cloud
supabase init
```

3. **Start Local Supabase**:
```bash
supabase start
```

This will spin up:
- PostgreSQL database (port 54322)
- API server (port 54321)
- Studio UI (port 54324)
- Auth server
- Storage server

4. **Apply Migrations**:
```bash
supabase db reset
```

This runs all migrations in order and applies seed data.

5. **Access Local Studio**:
```
http://localhost:54324
```

### Production Deployment

1. **Link to Supabase Project**:
```bash
supabase link --project-ref <your-project-ref>
```

2. **Push Migrations to Production**:
```bash
supabase db push
```

**WARNING**: Do NOT run `seed.sql` in production. It truncates all tables!

3. **Generate Types** (for TypeScript):
```bash
supabase gen types typescript --local > types/supabase.ts
```

## Migrations

### 00001_initial_schema.sql

Creates all core tables with:
- Primary keys (UUIDs)
- Foreign key constraints with proper `ON DELETE` rules
- Check constraints for valid values
- JSONB columns for flexible data
- Indexes for common queries

**Tables created**: `organizations`, `users`, `classes`, `class_enrollments`, `curricula`, `curriculum_lessons`, `curriculum_assignments`, `sessions`, `session_messages`, `user_progress`

### 00002_rls_policies.sql

Implements Row Level Security:

**Helper Functions**:
- `current_user_id()` - Get UUID from JWT
- `current_user_clerk_id()` - Get Clerk ID from JWT
- `is_teacher()`, `is_admin()` - Role checks
- `is_class_teacher()`, `is_class_student()` - Class membership checks

**Policy Examples**:
- Users can only read their own data
- Teachers can read students in their classes
- Students can only see their own sessions
- Public curricula are readable by all
- Admins have full access

### 00003_functions.sql

Business logic functions:

**`update_user_progress(user_id)`**
- Recalculates aggregate stats from completed sessions
- Updates band history (last 50 sessions)
- Updates topic history
- Called automatically by triggers

**`get_student_analytics(student_id)`**
- Returns comprehensive student statistics
- Includes: total sessions, avg bands, streaks, recent sessions
- Identifies weakest/strongest IELTS criteria
- Used by teacher dashboard

**`get_class_analytics(class_id)`**
- Returns class-wide statistics
- Includes: active students, total practice time, avg band
- Top performers and struggling students
- Topic and band distribution

**`get_band_progression(user_id, days)`**
- Returns daily band score averages over time
- Used for progress charts

**`calculate_streak(user_id)`**
- Calculates current and longest practice streak
- Used by gamification system

**`get_ielts_topics()`**
- Returns curated IELTS topics organized by part (1, 2, 3)

### 00004_triggers.sql

Automatic triggers:

**`updated_at` triggers**: Auto-update timestamp on row changes
**`update_progress_on_session_complete`**: Updates `user_progress` when session completes
**`validate_user_role`**: Ensures role is valid and student fields are only set for students
**`create_user_progress`**: Creates progress record when student user is created
**`update_user_activity`**: Updates `last_active_at` on session/message creation
**`validate_session_duration`**: Auto-calculates and validates session duration
**`validate_band_scores`**: Validates IELTS bands (0-9, 0.5 increments) and calculates overall
**`prevent_duplicate_enrollment`**: Prevents students from enrolling twice
**`validate_lesson_order`**: Ensures lesson order_index is unique within curriculum
**`validate_org_slug`**: Validates organization slug format
**`calculate_word_count`**: Auto-calculates word count from transcript

## Seed Data

### Development Data Created

**Organizations**:
- Demo Language School (pro plan)
- Global English Academy (enterprise plan)

**Users**:
- 1 admin
- 2 teachers (Sarah Johnson, Michael Chen)
- 10 students with diverse backgrounds:
  - 3 East Asian (Chinese, Japanese, Korean)
  - 2 South Asian (Hindi, Arabic)
  - 2 Southeast Asian (Vietnamese, Indonesian)
  - 2 Latin American (Spanish, Portuguese)
  - 1 European (French)

**Classes**:
- Beginner IELTS Prep
- Intermediate IELTS Speaking
- Advanced IELTS Mastery

**Curricula**:
- IELTS Part 1 - Personal Topics (8 lessons)
- IELTS Part 2 - Long Turn Mastery (6 lessons)
- IELTS Part 3 - Discussion Skills (5 lessons)

**Sessions**:
- 10 completed sessions with IELTS evaluations
- Range from Band 4.0 (beginner) to 7.5 (advanced)
- Includes transcripts and feedback

## Common Queries

### Get Student Progress
```sql
SELECT * FROM get_student_analytics('10000000-0000-0000-0000-000000000001');
```

### Get Class Analytics
```sql
SELECT * FROM get_class_analytics('c1111111-1111-1111-1111-111111111111');
```

### Get Band Progression (Last 30 Days)
```sql
SELECT * FROM get_band_progression('10000000-0000-0000-0000-000000000001', 30);
```

### List All Students in a Class
```sql
SELECT u.* FROM users u
JOIN class_enrollments ce ON u.id = ce.student_id
WHERE ce.class_id = 'c1111111-1111-1111-1111-111111111111'
  AND ce.status = 'active';
```

### Get Recent Sessions for a Student
```sql
SELECT * FROM sessions
WHERE user_id = '10000000-0000-0000-0000-000000000001'
  AND status = 'completed'
ORDER BY completed_at DESC
LIMIT 10;
```

### Calculate Average Band for a Class
```sql
SELECT
  AVG(s.overall_band) as class_avg_band,
  COUNT(*) as total_sessions
FROM sessions s
JOIN class_enrollments ce ON s.user_id = ce.student_id
WHERE ce.class_id = 'c1111111-1111-1111-1111-111111111111'
  AND s.status = 'completed'
  AND s.overall_band IS NOT NULL;
```

## Security Notes

### Row Level Security (RLS)

All tables have RLS enabled. Access is controlled by:

1. **Student Role**:
   - Can read/write own sessions, messages, progress
   - Can read enrolled classes and assigned curricula
   - Cannot access other students' data

2. **Teacher Role**:
   - Can read/write own classes and curricula
   - Can read students in their classes
   - Can read sessions from their classes
   - Cannot access other teachers' classes

3. **Admin Role**:
   - Full read/write access to all tables
   - Can manage organizations and users

### JWT Claims

RLS policies rely on JWT claims from Clerk:
- `sub`: User ID (Clerk ID)
- Mapped to `users.clerk_id` for database lookups

### Environment Variables

Required for production:
```env
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ... # For server-side operations
```

## Maintenance

### Creating New Migrations

```bash
supabase migration new <migration_name>
```

Example:
```bash
supabase migration new add_achievements_table
```

### Rolling Back Migrations

```bash
supabase db reset
```

**WARNING**: This drops all data! Use only in development.

### Backing Up Production Data

```bash
# Export schema
pg_dump -h db.xxx.supabase.co -U postgres -d postgres --schema-only > schema.sql

# Export data
pg_dump -h db.xxx.supabase.co -U postgres -d postgres --data-only > data.sql
```

### Performance Monitoring

Check slow queries:
```sql
SELECT * FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 20;
```

Analyze table usage:
```sql
SELECT schemaname, tablename, n_live_tup
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC;
```

## Troubleshooting

### Migration Fails

1. Check syntax errors in SQL files
2. Ensure migrations run in order (00001, 00002, etc.)
3. Check foreign key dependencies

### RLS Denies Access

1. Verify JWT token contains correct claims
2. Check `current_user_clerk_id()` returns expected value:
   ```sql
   SELECT current_user_clerk_id();
   ```
3. Test policies with different user roles

### Seed Data Won't Load

1. Ensure migrations are applied first
2. Check for UUID conflicts
3. Verify foreign key references exist

### Performance Issues

1. Run `ANALYZE` on tables:
   ```sql
   ANALYZE sessions;
   ```
2. Check index usage:
   ```sql
   SELECT * FROM pg_stat_user_indexes;
   ```
3. Add indexes for common query patterns

## Resources

- [Supabase Documentation](https://supabase.com/docs)
- [PostgreSQL 15 Docs](https://www.postgresql.org/docs/15/)
- [Row Level Security Guide](https://supabase.com/docs/guides/auth/row-level-security)
- [ConfiTalk Cloud Architecture](../ARCHITECTURE.md)

## Support

For questions or issues:
1. Check [ARCHITECTURE.md](../ARCHITECTURE.md) for system design
2. Review migration files for schema details
3. Test queries in local Supabase Studio
4. Contact: admin@confitalk.app
