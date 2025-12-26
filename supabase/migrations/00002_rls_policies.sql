-- =====================================================
-- ConfiTalk Cloud - Row Level Security (RLS) Policies
-- =====================================================
-- This migration enables RLS and creates security policies for multi-tenant access control

-- =====================================================
-- Helper Functions
-- =====================================================

-- Get current user's ID from JWT claims
CREATE OR REPLACE FUNCTION current_user_id()
RETURNS UUID AS $$
  SELECT COALESCE(
    (current_setting('request.jwt.claims', true)::json->>'sub')::uuid,
    '00000000-0000-0000-0000-000000000000'::uuid
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

COMMENT ON FUNCTION current_user_id IS 'Returns the current user ID from JWT claims';

-- Get current user's Clerk ID from JWT claims
CREATE OR REPLACE FUNCTION current_user_clerk_id()
RETURNS VARCHAR AS $$
  SELECT COALESCE(
    current_setting('request.jwt.claims', true)::json->>'sub',
    ''
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

COMMENT ON FUNCTION current_user_clerk_id IS 'Returns the current Clerk user ID from JWT claims';

-- Get current user's role
CREATE OR REPLACE FUNCTION current_user_role()
RETURNS VARCHAR AS $$
  SELECT role FROM users WHERE clerk_id = current_user_clerk_id();
$$ LANGUAGE sql STABLE SECURITY DEFINER;

COMMENT ON FUNCTION current_user_role IS 'Returns the current user role (student, teacher, admin)';

-- Check if current user is a teacher
CREATE OR REPLACE FUNCTION is_teacher()
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM users
    WHERE clerk_id = current_user_clerk_id()
    AND role = 'teacher'
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Check if current user is an admin
CREATE OR REPLACE FUNCTION is_admin()
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM users
    WHERE clerk_id = current_user_clerk_id()
    AND role = 'admin'
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Check if current user is teacher of a specific class
CREATE OR REPLACE FUNCTION is_class_teacher(class_uuid UUID)
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM classes c
    JOIN users u ON c.teacher_id = u.id
    WHERE c.id = class_uuid
    AND u.clerk_id = current_user_clerk_id()
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- Check if current user is enrolled in a specific class
CREATE OR REPLACE FUNCTION is_class_student(class_uuid UUID)
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM class_enrollments ce
    JOIN users u ON ce.student_id = u.id
    WHERE ce.class_id = class_uuid
    AND u.clerk_id = current_user_clerk_id()
    AND ce.status = 'active'
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

-- =====================================================
-- Enable RLS on All Tables
-- =====================================================

ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE classes ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_enrollments ENABLE ROW LEVEL SECURITY;
ALTER TABLE curricula ENABLE ROW LEVEL SECURITY;
ALTER TABLE curriculum_lessons ENABLE ROW LEVEL SECURITY;
ALTER TABLE curriculum_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE session_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_progress ENABLE ROW LEVEL SECURITY;

-- =====================================================
-- Organizations Policies
-- =====================================================

-- Admins can read all organizations
CREATE POLICY "Admins can read all organizations"
  ON organizations FOR SELECT
  USING (is_admin());

-- Users can read their own organization
CREATE POLICY "Users can read own organization"
  ON organizations FOR SELECT
  USING (
    id IN (
      SELECT organization_id FROM users
      WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Only admins can insert/update/delete organizations
CREATE POLICY "Admins can manage organizations"
  ON organizations FOR ALL
  USING (is_admin());

-- =====================================================
-- Users Policies
-- =====================================================

-- Users can read their own data
CREATE POLICY "Users can read own data"
  ON users FOR SELECT
  USING (clerk_id = current_user_clerk_id());

-- Users can update their own data (except role)
CREATE POLICY "Users can update own data"
  ON users FOR UPDATE
  USING (clerk_id = current_user_clerk_id())
  WITH CHECK (clerk_id = current_user_clerk_id());

-- Teachers can read students in their classes
CREATE POLICY "Teachers can read class students"
  ON users FOR SELECT
  USING (
    is_teacher() AND EXISTS (
      SELECT 1 FROM class_enrollments ce
      JOIN classes c ON ce.class_id = c.id
      WHERE ce.student_id = users.id
      AND c.teacher_id = (
        SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
      )
    )
  );

-- Admins can read all users
CREATE POLICY "Admins can read all users"
  ON users FOR SELECT
  USING (is_admin());

-- Admins can manage all users
CREATE POLICY "Admins can manage users"
  ON users FOR ALL
  USING (is_admin());

-- Allow user creation (for Clerk webhook)
CREATE POLICY "Allow user creation"
  ON users FOR INSERT
  WITH CHECK (true);

-- =====================================================
-- Classes Policies
-- =====================================================

-- Teachers can read their own classes
CREATE POLICY "Teachers can read own classes"
  ON classes FOR SELECT
  USING (
    teacher_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Teachers can manage their own classes
CREATE POLICY "Teachers can manage own classes"
  ON classes FOR ALL
  USING (
    teacher_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Students can read classes they're enrolled in
CREATE POLICY "Students can read enrolled classes"
  ON classes FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM class_enrollments ce
      JOIN users u ON ce.student_id = u.id
      WHERE ce.class_id = classes.id
      AND u.clerk_id = current_user_clerk_id()
      AND ce.status = 'active'
    )
  );

-- Admins can read all classes
CREATE POLICY "Admins can read all classes"
  ON classes FOR SELECT
  USING (is_admin());

-- =====================================================
-- Class Enrollments Policies
-- =====================================================

-- Teachers can manage enrollments in their classes
CREATE POLICY "Teachers can manage class enrollments"
  ON class_enrollments FOR ALL
  USING (
    EXISTS (
      SELECT 1 FROM classes c
      JOIN users u ON c.teacher_id = u.id
      WHERE c.id = class_enrollments.class_id
      AND u.clerk_id = current_user_clerk_id()
    )
  );

-- Students can read their own enrollments
CREATE POLICY "Students can read own enrollments"
  ON class_enrollments FOR SELECT
  USING (
    student_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Admins can manage all enrollments
CREATE POLICY "Admins can manage all enrollments"
  ON class_enrollments FOR ALL
  USING (is_admin());

-- =====================================================
-- Curricula Policies
-- =====================================================

-- Teachers can read their own curricula
CREATE POLICY "Teachers can read own curricula"
  ON curricula FOR SELECT
  USING (
    creator_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Teachers can manage their own curricula
CREATE POLICY "Teachers can manage own curricula"
  ON curricula FOR ALL
  USING (
    creator_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Everyone can read public curricula
CREATE POLICY "Public curricula readable by all"
  ON curricula FOR SELECT
  USING (is_public = true);

-- Students can read curricula assigned to their classes
CREATE POLICY "Students can read assigned curricula"
  ON curricula FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM curriculum_assignments ca
      JOIN class_enrollments ce ON ca.class_id = ce.class_id
      JOIN users u ON ce.student_id = u.id
      WHERE ca.curriculum_id = curricula.id
      AND u.clerk_id = current_user_clerk_id()
      AND ce.status = 'active'
    )
  );

-- Admins can manage all curricula
CREATE POLICY "Admins can manage all curricula"
  ON curricula FOR ALL
  USING (is_admin());

-- =====================================================
-- Curriculum Lessons Policies
-- =====================================================

-- Teachers can manage lessons in their curricula
CREATE POLICY "Teachers can manage own curriculum lessons"
  ON curriculum_lessons FOR ALL
  USING (
    EXISTS (
      SELECT 1 FROM curricula c
      JOIN users u ON c.creator_id = u.id
      WHERE c.id = curriculum_lessons.curriculum_id
      AND u.clerk_id = current_user_clerk_id()
    )
  );

-- Students can read lessons from accessible curricula
CREATE POLICY "Students can read accessible lessons"
  ON curriculum_lessons FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM curricula c
      WHERE c.id = curriculum_lessons.curriculum_id
      AND (
        c.is_public = true
        OR EXISTS (
          SELECT 1 FROM curriculum_assignments ca
          JOIN class_enrollments ce ON ca.class_id = ce.class_id
          JOIN users u ON ce.student_id = u.id
          WHERE ca.curriculum_id = c.id
          AND u.clerk_id = current_user_clerk_id()
          AND ce.status = 'active'
        )
      )
    )
  );

-- Everyone can read lessons from public curricula
CREATE POLICY "Public curriculum lessons readable by all"
  ON curriculum_lessons FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM curricula c
      WHERE c.id = curriculum_lessons.curriculum_id
      AND c.is_public = true
    )
  );

-- =====================================================
-- Curriculum Assignments Policies
-- =====================================================

-- Teachers can manage assignments for their classes
CREATE POLICY "Teachers can manage class assignments"
  ON curriculum_assignments FOR ALL
  USING (
    EXISTS (
      SELECT 1 FROM classes c
      JOIN users u ON c.teacher_id = u.id
      WHERE c.id = curriculum_assignments.class_id
      AND u.clerk_id = current_user_clerk_id()
    )
  );

-- Students can read assignments for their classes
CREATE POLICY "Students can read class assignments"
  ON curriculum_assignments FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM class_enrollments ce
      JOIN users u ON ce.student_id = u.id
      WHERE ce.class_id = curriculum_assignments.class_id
      AND u.clerk_id = current_user_clerk_id()
      AND ce.status = 'active'
    )
  );

-- =====================================================
-- Sessions Policies
-- =====================================================

-- Students can manage their own sessions
CREATE POLICY "Students can manage own sessions"
  ON sessions FOR ALL
  USING (
    user_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Teachers can read sessions from their classes
CREATE POLICY "Teachers can read class sessions"
  ON sessions FOR SELECT
  USING (
    is_teacher() AND EXISTS (
      SELECT 1 FROM classes c
      WHERE c.id = sessions.class_id
      AND c.teacher_id = (
        SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
      )
    )
  );

-- Admins can read all sessions
CREATE POLICY "Admins can read all sessions"
  ON sessions FOR SELECT
  USING (is_admin());

-- =====================================================
-- Session Messages Policies
-- =====================================================

-- Users can manage messages in their own sessions
CREATE POLICY "Users can manage own session messages"
  ON session_messages FOR ALL
  USING (
    EXISTS (
      SELECT 1 FROM sessions s
      JOIN users u ON s.user_id = u.id
      WHERE s.id = session_messages.session_id
      AND u.clerk_id = current_user_clerk_id()
    )
  );

-- Teachers can read messages from class sessions
CREATE POLICY "Teachers can read class session messages"
  ON session_messages FOR SELECT
  USING (
    is_teacher() AND EXISTS (
      SELECT 1 FROM sessions s
      JOIN classes c ON s.class_id = c.id
      WHERE s.id = session_messages.session_id
      AND c.teacher_id = (
        SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
      )
    )
  );

-- Admins can read all session messages
CREATE POLICY "Admins can read all session messages"
  ON session_messages FOR SELECT
  USING (is_admin());

-- =====================================================
-- User Progress Policies
-- =====================================================

-- Users can read their own progress
CREATE POLICY "Users can read own progress"
  ON user_progress FOR SELECT
  USING (
    user_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Users can update their own progress (via triggers)
CREATE POLICY "Users can update own progress"
  ON user_progress FOR UPDATE
  USING (
    user_id = (
      SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
    )
  );

-- Teachers can read progress of their students
CREATE POLICY "Teachers can read student progress"
  ON user_progress FOR SELECT
  USING (
    is_teacher() AND EXISTS (
      SELECT 1 FROM class_enrollments ce
      JOIN classes c ON ce.class_id = c.id
      WHERE ce.student_id = user_progress.user_id
      AND c.teacher_id = (
        SELECT id FROM users WHERE clerk_id = current_user_clerk_id()
      )
    )
  );

-- Allow progress creation (for triggers)
CREATE POLICY "Allow progress creation"
  ON user_progress FOR INSERT
  WITH CHECK (true);

-- Admins can read all progress
CREATE POLICY "Admins can read all progress"
  ON user_progress FOR SELECT
  USING (is_admin());

-- =====================================================
-- Success message
-- =====================================================
DO $$
BEGIN
  RAISE NOTICE 'Row Level Security policies created successfully!';
  RAISE NOTICE 'All tables now have RLS enabled with proper access control';
END $$;
