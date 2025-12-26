-- =====================================================
-- ConfiTalk Cloud - Schema Verification Tests
-- =====================================================
-- Run this file to verify database schema is correctly set up
-- Usage: psql -h localhost -p 54322 -U postgres -f test_schema.sql

\echo '======================================'
\echo 'ConfiTalk Cloud - Schema Verification'
\echo '======================================'
\echo ''

-- Test 1: Verify all tables exist
\echo 'Test 1: Checking if all tables exist...'
SELECT
  CASE
    WHEN COUNT(*) = 10 THEN '✓ All 10 tables exist'
    ELSE '✗ Missing tables: ' || (10 - COUNT(*))::text
  END as result
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
  AND table_name IN (
    'organizations', 'users', 'classes', 'class_enrollments',
    'curricula', 'curriculum_lessons', 'curriculum_assignments',
    'sessions', 'session_messages', 'user_progress'
  );

\echo ''

-- Test 2: Verify indexes
\echo 'Test 2: Checking indexes...'
SELECT COUNT(*) || ' indexes created' as result
FROM pg_indexes
WHERE schemaname = 'public';

\echo ''

-- Test 3: Verify RLS is enabled
\echo 'Test 3: Checking Row Level Security...'
SELECT
  tablename,
  CASE
    WHEN rowsecurity THEN '✓ RLS enabled'
    ELSE '✗ RLS disabled'
  END as rls_status
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename IN (
    'organizations', 'users', 'classes', 'class_enrollments',
    'curricula', 'curriculum_lessons', 'curriculum_assignments',
    'sessions', 'session_messages', 'user_progress'
  )
ORDER BY tablename;

\echo ''

-- Test 4: Verify functions exist
\echo 'Test 4: Checking database functions...'
SELECT
  routine_name,
  '✓ Function exists' as status
FROM information_schema.routines
WHERE routine_schema = 'public'
  AND routine_type = 'FUNCTION'
  AND routine_name IN (
    'current_user_id', 'current_user_clerk_id', 'is_teacher', 'is_admin',
    'update_user_progress', 'get_student_analytics', 'get_class_analytics',
    'get_band_progression', 'calculate_streak', 'get_ielts_topics'
  )
ORDER BY routine_name;

\echo ''

-- Test 5: Verify triggers
\echo 'Test 5: Checking triggers...'
SELECT COUNT(*) || ' triggers created' as result
FROM information_schema.triggers
WHERE trigger_schema = 'public';

\echo ''

-- Test 6: Check seed data
\echo 'Test 6: Verifying seed data...'
SELECT 'Organizations: ' || COUNT(*)::text FROM organizations
UNION ALL
SELECT 'Users: ' || COUNT(*)::text FROM users
UNION ALL
SELECT 'Classes: ' || COUNT(*)::text FROM classes
UNION ALL
SELECT 'Curricula: ' || COUNT(*)::text FROM curricula
UNION ALL
SELECT 'Lessons: ' || COUNT(*)::text FROM curriculum_lessons
UNION ALL
SELECT 'Sessions: ' || COUNT(*)::text FROM sessions
UNION ALL
SELECT 'Enrollments: ' || COUNT(*)::text FROM class_enrollments;

\echo ''

-- Test 7: Verify foreign keys
\echo 'Test 7: Checking foreign key constraints...'
SELECT COUNT(*) || ' foreign key constraints' as result
FROM information_schema.table_constraints
WHERE constraint_schema = 'public'
  AND constraint_type = 'FOREIGN KEY';

\echo ''

-- Test 8: Test sample queries
\echo 'Test 8: Testing sample queries...'

\echo '  - Student analytics query...'
SELECT COUNT(*) || ' student(s) have analytics' as result
FROM users
WHERE role = 'student'
  AND EXISTS (SELECT 1 FROM get_student_analytics(users.id));

\echo '  - Class analytics query...'
SELECT COUNT(*) || ' class(es) have analytics' as result
FROM classes
WHERE EXISTS (SELECT 1 FROM get_class_analytics(classes.id));

\echo '  - Band progression query...'
SELECT COUNT(*) || ' user(s) have band history' as result
FROM users
WHERE role = 'student'
  AND EXISTS (SELECT 1 FROM get_band_progression(users.id, 90));

\echo ''

-- Test 9: Check data integrity
\echo 'Test 9: Checking data integrity...'

\echo '  - All users have valid roles...'
SELECT
  CASE
    WHEN COUNT(*) = 0 THEN '✓ All users have valid roles'
    ELSE '✗ ' || COUNT(*)::text || ' users with invalid roles'
  END as result
FROM users
WHERE role NOT IN ('student', 'teacher', 'admin');

\echo '  - All sessions have valid band scores...'
SELECT
  CASE
    WHEN COUNT(*) = 0 THEN '✓ All band scores are valid'
    ELSE '✗ ' || COUNT(*)::text || ' sessions with invalid bands'
  END as result
FROM sessions
WHERE overall_band IS NOT NULL
  AND (overall_band < 0 OR overall_band > 9 OR (overall_band * 2)::INTEGER != overall_band * 2);

\echo '  - All enrollments link to valid students...'
SELECT
  CASE
    WHEN COUNT(*) = 0 THEN '✓ All enrollments are valid'
    ELSE '✗ ' || COUNT(*)::text || ' invalid enrollments'
  END as result
FROM class_enrollments ce
LEFT JOIN users u ON ce.student_id = u.id
WHERE u.id IS NULL OR u.role != 'student';

\echo ''

-- Test 10: Performance checks
\echo 'Test 10: Performance diagnostics...'

\echo '  - Table sizes...'
SELECT
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 5;

\echo ''
\echo '======================================'
\echo 'Schema verification complete!'
\echo '======================================'
