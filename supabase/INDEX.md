# ConfiTalk Cloud - Supabase Database Index

**Version**: 1.0.0
**Last Updated**: 2025-12-13
**PostgreSQL Version**: 15+
**Supabase Compatible**: Yes

---

## Quick Navigation

### Getting Started
- [QUICKSTART.md](./QUICKSTART.md) - 5-minute setup guide
- [README.md](./README.md) - Comprehensive documentation
- [SCHEMA_DIAGRAM.md](./SCHEMA_DIAGRAM.md) - Visual database schema

### Files

#### Migration Files (migrations/)
1. [00001_initial_schema.sql](./migrations/00001_initial_schema.sql) - **319 lines**
   - Creates 10 core tables with constraints
   - Primary keys, foreign keys, indexes
   - Check constraints for valid values

2. [00002_rls_policies.sql](./migrations/00002_rls_policies.sql) - **478 lines**
   - Enables Row Level Security (RLS) on all tables
   - 40+ security policies for multi-tenant access
   - Helper functions for JWT authentication

3. [00003_functions.sql](./migrations/00003_functions.sql) - **575 lines**
   - 6 database functions for analytics and progress tracking
   - Student analytics, class analytics, band progression
   - Streak calculation, IELTS topics

4. [00004_triggers.sql](./migrations/00004_triggers.sql) - **403 lines**
   - 12 automatic triggers
   - Auto-update timestamps, progress, streaks
   - Data validation and integrity checks

#### Data Files
- [seed.sql](./seed.sql) - **384 lines**
  - Sample data for development
  - 2 organizations, 13 users, 3 classes, 3 curricula, 10 sessions
  - **WARNING**: Truncates all tables! Development only!

- [test_schema.sql](./test_schema.sql) - **180 lines**
  - Verification script for database setup
  - 10 automated tests
  - Run after applying migrations

#### Configuration
- [config.toml](./config.toml) - **177 lines**
  - Supabase CLI configuration
  - Local development settings
  - Port configurations, auth settings

- [.env.example](./.env.example) - **36 lines**
  - Environment variable template
  - Supabase credentials, Clerk integration
  - Copy to `.env` and fill in values

---

## Database Statistics

### Tables Created: 10

| Table | Rows (Seed) | Purpose |
|-------|-------------|---------|
| organizations | 2 | Schools, companies |
| users | 13 | Students, teachers, admins |
| classes | 3 | Teacher-managed groups |
| class_enrollments | 10 | Student-class relationships |
| curricula | 3 | Lesson plans |
| curriculum_lessons | 19 | Individual lessons |
| curriculum_assignments | 3 | Curricula assigned to classes |
| sessions | 10 | Speaking practice sessions |
| session_messages | 7 | Conversation history |
| user_progress | 10 | Aggregate statistics |

### Indexes: 30+
- Primary key indexes (10)
- Foreign key indexes (20+)
- Performance indexes for common queries

### Functions: 10
- Helper functions (6): JWT auth, role checks
- Business logic (4): Analytics, progress, streaks

### Triggers: 12
- Auto-update timestamps (5)
- Progress tracking (2)
- Data validation (5)

### RLS Policies: 40+
- Student policies (10+)
- Teacher policies (15+)
- Admin policies (5+)
- Public access policies (10+)

---

## Total Code

```
Migration Files:    1,775 lines
Seed Data:           384 lines
Test Scripts:        180 lines
Configuration:       213 lines
Documentation:     1,188 lines
─────────────────────────────
TOTAL:             3,740 lines
```

---

## Key Features

### Multi-Tenancy
- Organization-level isolation
- Row Level Security (RLS) for data protection
- Role-based access control (student, teacher, admin)

### IELTS Evaluation
- 4-criteria scoring (Fluency, Lexical, Grammar, Pronunciation)
- Band 0-9 with 0.5 increments
- Automatic overall band calculation

### Adaptive Coaching
- Student proficiency levels (beginner, intermediate, advanced)
- Cultural regions (10+ supported)
- Native language tracking (20+ languages)
- Coach style preferences

### Analytics & Progress
- Real-time progress tracking
- Band score progression charts
- Practice streak calculation
- Class-wide analytics for teachers

### Curriculum Management
- Teacher-created lesson plans
- IELTS Part 1, 2, 3 lessons
- Resource attachments (PDFs, videos)
- Assignment tracking with due dates

---

## Usage Examples

### Start Local Development
```bash
cd /home/determ/Projects/ConfiTalk-Cloud
supabase start
```

### Apply Migrations
```bash
supabase db reset
```

### Test Schema
```bash
psql postgresql://postgres:postgres@localhost:54322/postgres -f supabase/test_schema.sql
```

### Push to Production
```bash
supabase link --project-ref <your-ref>
supabase db push
```

---

## Common Queries

### Get Student Analytics
```sql
SELECT * FROM get_student_analytics('user-uuid-here');
```

### Get Class Performance
```sql
SELECT * FROM get_class_analytics('class-uuid-here');
```

### Recent Sessions
```sql
SELECT * FROM sessions
WHERE user_id = 'user-uuid'
  AND status = 'completed'
ORDER BY completed_at DESC
LIMIT 10;
```

### Band Progression (30 days)
```sql
SELECT * FROM get_band_progression('user-uuid', 30);
```

---

## Security Model

### Authentication
- Clerk integration via JWT
- JWT claims contain user ID
- RLS policies verify user identity

### Authorization
- **Students**: Can only access own data
- **Teachers**: Can access students in their classes
- **Admins**: Can access all data
- **Public**: Can read public curricula

### Data Protection
- All tables have RLS enabled
- Service role key required for admin operations
- Automatic audit trails via timestamps

---

## File Dependencies

```
migrations/
├── 00001_initial_schema.sql     (run first)
├── 00002_rls_policies.sql       (depends on 00001)
├── 00003_functions.sql          (depends on 00001)
└── 00004_triggers.sql           (depends on 00001-00003)

seed.sql                         (depends on all migrations)
test_schema.sql                  (depends on all migrations + seed)
```

---

## Version History

### v1.0.0 (2025-12-13)
- Initial schema with 10 tables
- Row Level Security implementation
- 10 database functions
- 12 automatic triggers
- Comprehensive seed data
- Full documentation

---

## Next Steps

1. **Local Development**:
   ```bash
   supabase start
   ```

2. **Verify Setup**:
   ```bash
   psql postgresql://postgres:postgres@localhost:54322/postgres -f supabase/test_schema.sql
   ```

3. **Explore Data**:
   - Open Studio: http://localhost:54324
   - View tables, run queries, test RLS

4. **Production Deployment**:
   ```bash
   supabase link --project-ref <your-ref>
   supabase db push
   ```

5. **Integrate with App**:
   - Install `@supabase/supabase-js`
   - Set environment variables
   - Connect from Next.js/FastAPI

---

## Support & Resources

### Documentation
- [Supabase Docs](https://supabase.com/docs)
- [PostgreSQL 15 Docs](https://www.postgresql.org/docs/15/)
- [Row Level Security Guide](https://supabase.com/docs/guides/auth/row-level-security)

### Architecture
- [ConfiTalk Cloud Architecture](../ARCHITECTURE.md)
- Database schema follows ARCHITECTURE.md specifications

### Troubleshooting
See [QUICKSTART.md](./QUICKSTART.md) troubleshooting section

---

## License

Proprietary - ConfiTalk Cloud
© 2025 ConfiTalk. All rights reserved.

---

**Last Verified**: 2025-12-13
**Schema Version**: 1.0.0
**Compatible with**: Supabase CLI v1.123.4+, PostgreSQL 15+
