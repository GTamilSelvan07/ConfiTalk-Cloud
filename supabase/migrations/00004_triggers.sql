-- =====================================================
-- ConfiTalk Cloud - Database Triggers
-- =====================================================
-- Automatic triggers for updated_at timestamps, progress tracking, and validation

-- =====================================================
-- Generic updated_at trigger function
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_set_updated_at IS 'Automatically updates the updated_at timestamp on row updates';

-- =====================================================
-- Apply updated_at trigger to all relevant tables
-- =====================================================

-- Organizations
CREATE TRIGGER set_organizations_updated_at
  BEFORE UPDATE ON organizations
  FOR EACH ROW
  EXECUTE FUNCTION trigger_set_updated_at();

-- Users
CREATE TRIGGER set_users_updated_at
  BEFORE UPDATE ON users
  FOR EACH ROW
  EXECUTE FUNCTION trigger_set_updated_at();

-- Classes
CREATE TRIGGER set_classes_updated_at
  BEFORE UPDATE ON classes
  FOR EACH ROW
  EXECUTE FUNCTION trigger_set_updated_at();

-- Curricula
CREATE TRIGGER set_curricula_updated_at
  BEFORE UPDATE ON curricula
  FOR EACH ROW
  EXECUTE FUNCTION trigger_set_updated_at();

-- Curriculum Lessons
CREATE TRIGGER set_curriculum_lessons_updated_at
  BEFORE UPDATE ON curriculum_lessons
  FOR EACH ROW
  EXECUTE FUNCTION trigger_set_updated_at();

-- =====================================================
-- Trigger: Auto-update user_progress on session completion
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_update_progress_on_session_complete()
RETURNS TRIGGER AS $$
BEGIN
  -- Only trigger when session status changes to 'completed'
  IF NEW.status = 'completed' AND (OLD.status IS NULL OR OLD.status != 'completed') THEN
    -- Update user progress asynchronously
    PERFORM update_user_progress(NEW.user_id);

    -- Also recalculate streak
    UPDATE user_progress
    SET
      current_streak_days = (SELECT current_streak FROM calculate_streak(NEW.user_id)),
      longest_streak_days = GREATEST(
        longest_streak_days,
        (SELECT longest_streak FROM calculate_streak(NEW.user_id))
      )
    WHERE user_id = NEW.user_id;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_update_progress_on_session_complete IS 'Updates user_progress when a session is completed';

CREATE TRIGGER update_progress_on_session_complete
  AFTER INSERT OR UPDATE ON sessions
  FOR EACH ROW
  WHEN (NEW.status = 'completed')
  EXECUTE FUNCTION trigger_update_progress_on_session_complete();

-- =====================================================
-- Trigger: Validate user role on insert
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_validate_user_role()
RETURNS TRIGGER AS $$
BEGIN
  -- Ensure role is valid
  IF NEW.role NOT IN ('student', 'teacher', 'admin') THEN
    RAISE EXCEPTION 'Invalid user role: %. Must be student, teacher, or admin', NEW.role;
  END IF;

  -- Ensure student-specific fields are only set for students
  IF NEW.role != 'student' THEN
    IF NEW.native_language IS NOT NULL
      OR NEW.proficiency_level IS NOT NULL
      OR NEW.cultural_region IS NOT NULL
      OR NEW.coach_style IS NOT NULL
    THEN
      RAISE EXCEPTION 'Student-specific fields can only be set for users with role=student';
    END IF;
  END IF;

  -- Initialize last_active_at
  IF NEW.last_active_at IS NULL THEN
    NEW.last_active_at = NOW();
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_validate_user_role IS 'Validates user role and student-specific fields on insert/update';

CREATE TRIGGER validate_user_role
  BEFORE INSERT OR UPDATE ON users
  FOR EACH ROW
  EXECUTE FUNCTION trigger_validate_user_role();

-- =====================================================
-- Trigger: Create user_progress record on user creation
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_create_user_progress()
RETURNS TRIGGER AS $$
BEGIN
  -- Only create progress for students
  IF NEW.role = 'student' THEN
    INSERT INTO user_progress (user_id, updated_at)
    VALUES (NEW.id, NOW())
    ON CONFLICT (user_id) DO NOTHING;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_create_user_progress IS 'Automatically creates user_progress record when a student user is created';

CREATE TRIGGER create_user_progress
  AFTER INSERT ON users
  FOR EACH ROW
  EXECUTE FUNCTION trigger_create_user_progress();

-- =====================================================
-- Trigger: Update user last_active_at on session activity
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_update_user_activity()
RETURNS TRIGGER AS $$
BEGIN
  UPDATE users
  SET last_active_at = NOW()
  WHERE id = NEW.user_id;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_update_user_activity IS 'Updates user last_active_at when they create a session or message';

CREATE TRIGGER update_user_activity_on_session
  AFTER INSERT ON sessions
  FOR EACH ROW
  EXECUTE FUNCTION trigger_update_user_activity();

CREATE TRIGGER update_user_activity_on_message
  AFTER INSERT ON session_messages
  FOR EACH ROW
  WHEN (NEW.role = 'user')
  EXECUTE FUNCTION trigger_update_user_activity();

-- =====================================================
-- Trigger: Validate session duration on completion
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_validate_session_duration()
RETURNS TRIGGER AS $$
BEGIN
  -- Calculate duration if not provided
  IF NEW.status = 'completed' AND NEW.completed_at IS NOT NULL THEN
    IF NEW.duration_seconds IS NULL THEN
      NEW.duration_seconds = EXTRACT(EPOCH FROM (NEW.completed_at - NEW.started_at))::INTEGER;
    END IF;

    -- Validate duration is reasonable (between 1 second and 2 hours)
    IF NEW.duration_seconds < 1 OR NEW.duration_seconds > 7200 THEN
      RAISE EXCEPTION 'Invalid session duration: % seconds. Must be between 1 and 7200', NEW.duration_seconds;
    END IF;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_validate_session_duration IS 'Validates and auto-calculates session duration on completion';

CREATE TRIGGER validate_session_duration
  BEFORE INSERT OR UPDATE ON sessions
  FOR EACH ROW
  WHEN (NEW.status = 'completed')
  EXECUTE FUNCTION trigger_validate_session_duration();

-- =====================================================
-- Trigger: Validate IELTS band scores
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_validate_band_scores()
RETURNS TRIGGER AS $$
BEGIN
  -- Only validate when scores are provided
  IF NEW.overall_band IS NOT NULL THEN
    -- Check all scores are between 0 and 9 with 0.5 increments
    IF NEW.overall_band < 0 OR NEW.overall_band > 9
      OR (NEW.overall_band * 2)::INTEGER != NEW.overall_band * 2
    THEN
      RAISE EXCEPTION 'Invalid overall_band: %. Must be between 0-9 with 0.5 increments', NEW.overall_band;
    END IF;

    -- Validate individual criteria if provided
    IF NEW.fluency_band IS NOT NULL AND (
      NEW.fluency_band < 0 OR NEW.fluency_band > 9
      OR (NEW.fluency_band * 2)::INTEGER != NEW.fluency_band * 2
    ) THEN
      RAISE EXCEPTION 'Invalid fluency_band: %. Must be between 0-9 with 0.5 increments', NEW.fluency_band;
    END IF;

    IF NEW.lexical_band IS NOT NULL AND (
      NEW.lexical_band < 0 OR NEW.lexical_band > 9
      OR (NEW.lexical_band * 2)::INTEGER != NEW.lexical_band * 2
    ) THEN
      RAISE EXCEPTION 'Invalid lexical_band: %. Must be between 0-9 with 0.5 increments', NEW.lexical_band;
    END IF;

    IF NEW.grammar_band IS NOT NULL AND (
      NEW.grammar_band < 0 OR NEW.grammar_band > 9
      OR (NEW.grammar_band * 2)::INTEGER != NEW.grammar_band * 2
    ) THEN
      RAISE EXCEPTION 'Invalid grammar_band: %. Must be between 0-9 with 0.5 increments', NEW.grammar_band;
    END IF;

    IF NEW.pronunciation_band IS NOT NULL AND (
      NEW.pronunciation_band < 0 OR NEW.pronunciation_band > 9
      OR (NEW.pronunciation_band * 2)::INTEGER != NEW.pronunciation_band * 2
    ) THEN
      RAISE EXCEPTION 'Invalid pronunciation_band: %. Must be between 0-9 with 0.5 increments', NEW.pronunciation_band;
    END IF;

    -- Calculate overall_band as average of 4 criteria if not provided
    IF NEW.fluency_band IS NOT NULL
      AND NEW.lexical_band IS NOT NULL
      AND NEW.grammar_band IS NOT NULL
      AND NEW.pronunciation_band IS NOT NULL
    THEN
      -- Round to nearest 0.5
      NEW.overall_band = ROUND(
        (NEW.fluency_band + NEW.lexical_band + NEW.grammar_band + NEW.pronunciation_band) / 4.0 * 2
      ) / 2.0;
    END IF;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_validate_band_scores IS 'Validates IELTS band scores and auto-calculates overall band';

CREATE TRIGGER validate_band_scores
  BEFORE INSERT OR UPDATE ON sessions
  FOR EACH ROW
  WHEN (NEW.overall_band IS NOT NULL)
  EXECUTE FUNCTION trigger_validate_band_scores();

-- =====================================================
-- Trigger: Prevent enrollment duplicates
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_prevent_duplicate_enrollment()
RETURNS TRIGGER AS $$
BEGIN
  -- Check if student is already enrolled (regardless of status)
  IF EXISTS (
    SELECT 1 FROM class_enrollments
    WHERE class_id = NEW.class_id
      AND student_id = NEW.student_id
      AND id != COALESCE(NEW.id, '00000000-0000-0000-0000-000000000000'::uuid)
  ) THEN
    RAISE EXCEPTION 'Student is already enrolled in this class';
  END IF;

  -- Ensure student role
  IF NOT EXISTS (
    SELECT 1 FROM users
    WHERE id = NEW.student_id
      AND role = 'student'
  ) THEN
    RAISE EXCEPTION 'Only users with role=student can be enrolled in classes';
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_prevent_duplicate_enrollment IS 'Prevents duplicate enrollments and validates student role';

CREATE TRIGGER prevent_duplicate_enrollment
  BEFORE INSERT OR UPDATE ON class_enrollments
  FOR EACH ROW
  EXECUTE FUNCTION trigger_prevent_duplicate_enrollment();

-- =====================================================
-- Trigger: Ensure curriculum lesson order uniqueness
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_validate_lesson_order()
RETURNS TRIGGER AS $$
BEGIN
  -- Check if order_index is unique within curriculum
  IF EXISTS (
    SELECT 1 FROM curriculum_lessons
    WHERE curriculum_id = NEW.curriculum_id
      AND order_index = NEW.order_index
      AND id != COALESCE(NEW.id, '00000000-0000-0000-0000-000000000000'::uuid)
  ) THEN
    RAISE EXCEPTION 'Lesson order_index % already exists in curriculum', NEW.order_index;
  END IF;

  -- Ensure order_index is non-negative
  IF NEW.order_index < 0 THEN
    RAISE EXCEPTION 'Lesson order_index must be non-negative';
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_validate_lesson_order IS 'Validates curriculum lesson order uniqueness';

CREATE TRIGGER validate_lesson_order
  BEFORE INSERT OR UPDATE ON curriculum_lessons
  FOR EACH ROW
  EXECUTE FUNCTION trigger_validate_lesson_order();

-- =====================================================
-- Trigger: Validate organization slug format
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_validate_org_slug()
RETURNS TRIGGER AS $$
BEGIN
  -- Ensure slug is lowercase and alphanumeric with hyphens only
  IF NEW.slug !~ '^[a-z0-9-]+$' THEN
    RAISE EXCEPTION 'Organization slug must be lowercase alphanumeric with hyphens only: %', NEW.slug;
  END IF;

  -- Ensure slug is at least 3 characters
  IF LENGTH(NEW.slug) < 3 THEN
    RAISE EXCEPTION 'Organization slug must be at least 3 characters';
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_validate_org_slug IS 'Validates organization slug format (lowercase, alphanumeric, hyphens)';

CREATE TRIGGER validate_org_slug
  BEFORE INSERT OR UPDATE ON organizations
  FOR EACH ROW
  EXECUTE FUNCTION trigger_validate_org_slug();

-- =====================================================
-- Trigger: Auto-calculate word count from transcript
-- =====================================================
CREATE OR REPLACE FUNCTION trigger_calculate_word_count()
RETURNS TRIGGER AS $$
BEGIN
  IF NEW.transcript IS NOT NULL AND NEW.word_count IS NULL THEN
    -- Simple word count (split by whitespace)
    NEW.word_count = array_length(
      regexp_split_to_array(trim(NEW.transcript), E'\\s+'),
      1
    );
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION trigger_calculate_word_count IS 'Auto-calculates word count from session transcript';

CREATE TRIGGER calculate_word_count
  BEFORE INSERT OR UPDATE ON sessions
  FOR EACH ROW
  WHEN (NEW.transcript IS NOT NULL)
  EXECUTE FUNCTION trigger_calculate_word_count();

-- =====================================================
-- Success message
-- =====================================================
DO $$
BEGIN
  RAISE NOTICE 'Database triggers created successfully!';
  RAISE NOTICE 'Triggers installed for: updated_at timestamps, progress tracking, validation, activity tracking';
END $$;
