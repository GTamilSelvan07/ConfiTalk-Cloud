# ConfiTalk Cloud - Database Quick Start

Get your ConfiTalk Cloud database up and running in 5 minutes.

## Prerequisites

- [Supabase CLI](https://supabase.com/docs/guides/cli) installed
- Docker Desktop running (for local development)
- PostgreSQL client (optional, for testing)

## Local Development Setup

### 1. Install Supabase CLI

```bash
# macOS
brew install supabase/tap/supabase

# Windows (PowerShell)
scoop bucket add supabase https://github.com/supabase/scoop-bucket.git
scoop install supabase

# Linux
curl -fsSL https://github.com/supabase/cli/releases/download/v1.123.4/supabase_1.123.4_linux_amd64.tar.gz | tar -xz
sudo mv supabase /usr/local/bin/
```

Or use NPM:
```bash
npm install -g supabase
```

### 2. Start Supabase

```bash
cd /home/determ/Projects/ConfiTalk-Cloud
supabase start
```

This will:
- Pull Docker images (first time only, ~5 min)
- Start PostgreSQL, API, Auth, Storage, Studio
- Apply all migrations automatically
- Load seed data

**Expected Output**:
```
Started supabase local development setup.

         API URL: http://localhost:54321
          DB URL: postgresql://postgres:postgres@localhost:54322/postgres
      Studio URL: http://localhost:54324
    Inbucket URL: http://localhost:54325
      JWT secret: super-secret-jwt-token-with-at-least-32-characters-long
        anon key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
service_role key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 3. Access Supabase Studio

Open your browser to:
```
http://localhost:54324
```

**Login credentials**: No login required for local development

### 4. Verify Installation

Run the test script:
```bash
psql postgresql://postgres:postgres@localhost:54322/postgres -f supabase/test_schema.sql
```

Or check in Studio:
- Table Editor → Should see 10 tables
- SQL Editor → Run: `SELECT COUNT(*) FROM users;` → Should return 13

## Production Setup

### 1. Create Supabase Project

1. Go to [https://supabase.com/dashboard](https://supabase.com/dashboard)
2. Click "New Project"
3. Fill in:
   - Name: `confitalk-cloud`
   - Database Password: (save this!)
   - Region: Choose closest to your users
   - Plan: Start with Free tier

### 2. Link Local Project

```bash
supabase login
supabase link --project-ref <your-project-ref>
```

Find your project ref in the Supabase dashboard URL:
`https://supabase.com/dashboard/project/<your-project-ref>`

### 3. Push Migrations

```bash
supabase db push
```

This applies all migrations to production.

**WARNING**: Do NOT run `seed.sql` in production!

### 4. Set Environment Variables

In your production environment (Vercel, Railway, etc.):

```env
SUPABASE_URL=https://<your-project-ref>.supabase.co
SUPABASE_ANON_KEY=<your-anon-key>
SUPABASE_SERVICE_ROLE_KEY=<your-service-role-key>
```

Get these from: Supabase Dashboard → Settings → API

## Common Tasks

### Apply New Migration

```bash
# Create migration file
supabase migration new add_feature_name

# Edit the file in supabase/migrations/

# Apply locally
supabase db reset

# Push to production
supabase db push
```

### Reset Local Database

```bash
supabase db reset
```

This will:
- Drop all tables
- Re-run all migrations
- Re-apply seed data

### Stop Supabase

```bash
supabase stop
```

### View Logs

```bash
supabase logs
```

### Generate TypeScript Types

```bash
supabase gen types typescript --local > types/supabase.ts
```

## Connecting from Your App

### TypeScript/JavaScript (Node.js, Next.js)

```bash
npm install @supabase/supabase-js
```

```typescript
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_ANON_KEY!
)

// Query with RLS
const { data, error } = await supabase
  .from('sessions')
  .select('*')
  .eq('user_id', userId)

// Server-side with service role (bypasses RLS)
const supabaseAdmin = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SERVICE_ROLE_KEY!
)
```

### Python (FastAPI)

```bash
pip install supabase
```

```python
from supabase import create_client

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_ANON_KEY"]
)

# Query with RLS
response = supabase.table('sessions') \
    .select('*') \
    .eq('user_id', user_id) \
    .execute()

sessions = response.data
```

### Direct PostgreSQL Connection

```bash
psql postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-REF].supabase.co:5432/postgres
```

## Sample Queries

### Get Student Progress

```sql
SELECT * FROM get_student_analytics('10000000-0000-0000-0000-000000000001');
```

### Get Class Analytics

```sql
SELECT * FROM get_class_analytics('c1111111-1111-1111-1111-111111111111');
```

### Get Recent Sessions

```sql
SELECT
  s.id,
  s.topic,
  s.overall_band,
  s.completed_at,
  u.full_name as student_name
FROM sessions s
JOIN users u ON s.user_id = u.id
WHERE s.status = 'completed'
ORDER BY s.completed_at DESC
LIMIT 10;
```

### Get Band Progression (Chart Data)

```sql
SELECT * FROM get_band_progression('10000000-0000-0000-0000-000000000001', 30);
```

### List Students in a Class

```sql
SELECT
  u.id,
  u.full_name,
  u.email,
  u.proficiency_level,
  ce.enrolled_at
FROM users u
JOIN class_enrollments ce ON u.id = ce.student_id
WHERE ce.class_id = 'c1111111-1111-1111-1111-111111111111'
  AND ce.status = 'active'
ORDER BY u.full_name;
```

## Troubleshooting

### "supabase: command not found"

Make sure Supabase CLI is in your PATH:
```bash
which supabase
```

### Docker not running

Supabase CLI requires Docker. Start Docker Desktop first:
```bash
docker ps
```

### Port already in use

If ports 54321-54327 are in use:
```bash
# Stop Supabase
supabase stop

# Kill process on port
lsof -ti:54321 | xargs kill -9

# Restart
supabase start
```

### Migrations fail

```bash
# Check for syntax errors
cat supabase/migrations/00001_initial_schema.sql

# Check migration status
supabase migration list

# Reset and try again
supabase db reset
```

### RLS blocks queries

Test RLS policies:
```sql
-- Check current user
SELECT current_user_clerk_id();

-- Test as specific user (set JWT claims)
SET request.jwt.claims = '{"sub": "clerk_student_001"}';

-- Now query should work
SELECT * FROM sessions WHERE user_id = (SELECT id FROM users WHERE clerk_id = 'clerk_student_001');
```

### Can't connect from app

1. Check environment variables are set
2. Verify API key is correct
3. Check network/firewall settings
4. Enable RLS policies (they might be blocking)

## Next Steps

1. **Read the Schema**: Review [README.md](./README.md) for detailed schema documentation
2. **Test Queries**: Try sample queries in Supabase Studio SQL Editor
3. **Integrate Auth**: Set up Clerk → Supabase JWT integration
4. **Build APIs**: Create Next.js API routes or FastAPI endpoints
5. **Deploy**: Push to production and monitor with Supabase Dashboard

## Resources

- [Supabase Documentation](https://supabase.com/docs)
- [Supabase CLI Reference](https://supabase.com/docs/guides/cli)
- [Row Level Security](https://supabase.com/docs/guides/auth/row-level-security)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/15/)
- [ConfiTalk Architecture](../ARCHITECTURE.md)

## Support

- GitHub Issues: [ConfiTalk-Cloud Issues](https://github.com/your-org/confitalk-cloud/issues)
- Email: admin@confitalk.app
- Discord: [Join our community](https://discord.gg/confitalk)
