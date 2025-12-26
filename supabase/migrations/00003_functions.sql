-- =====================================================
-- ConfiTalk Cloud - Database Functions
-- =====================================================
-- Business logic functions for analytics, progress tracking, and data aggregation

-- =====================================================
-- Function: update_user_progress
-- Recalculates user progress stats based on completed sessions
-- =====================================================
CREATE OR REPLACE FUNCTION update_user_progress(target_user_id UUID)
RETURNS void AS $$
DECLARE
  v_total_sessions INTEGER;
  v_total_minutes INTEGER;
  v_avg_overall DECIMAL(2,1);
  v_avg_fluency DECIMAL(2,1);
  v_avg_lexical DECIMAL(2,1);
  v_avg_grammar DECIMAL(2,1);
  v_avg_pronunciation DECIMAL(2,1);
  v_band_history JSONB;
  v_topic_history JSONB;
BEGIN
  -- Calculate aggregate stats
  SELECT
    COUNT(*),
    COALESCE(SUM(duration_seconds) / 60, 0),
    ROUND(AVG(overall_band), 1),
    ROUND(AVG(fluency_band), 1),
    ROUND(AVG(lexical_band), 1),
    ROUND(AVG(grammar_band), 1),
    ROUND(AVG(pronunciation_band), 1)
  INTO
    v_total_sessions,
    v_total_minutes,
    v_avg_overall,
    v_avg_fluency,
    v_avg_lexical,
    v_avg_grammar,
    v_avg_pronunciation
  FROM sessions
  WHERE user_id = target_user_id
    AND status = 'completed'
    AND overall_band IS NOT NULL;

  -- Build band history (last 50 sessions)
  SELECT COALESCE(
    jsonb_agg(
      jsonb_build_object(
        'date', completed_at,
        'overall_band', overall_band,
        'fluency_band', fluency_band,
        'lexical_band', lexical_band,
        'grammar_band', grammar_band,
        'pronunciation_band', pronunciation_band
      ) ORDER BY completed_at DESC
    ),
    '[]'::jsonb
  )
  INTO v_band_history
  FROM (
    SELECT completed_at, overall_band, fluency_band, lexical_band, grammar_band, pronunciation_band
    FROM sessions
    WHERE user_id = target_user_id
      AND status = 'completed'
      AND overall_band IS NOT NULL
    ORDER BY completed_at DESC
    LIMIT 50
  ) recent_sessions;

  -- Build topic history (aggregated)
  SELECT COALESCE(
    jsonb_agg(
      jsonb_build_object(
        'topic', topic,
        'count', count,
        'avg_band', avg_band
      )
    ),
    '[]'::jsonb
  )
  INTO v_topic_history
  FROM (
    SELECT
      topic,
      COUNT(*) as count,
      ROUND(AVG(overall_band), 1) as avg_band
    FROM sessions
    WHERE user_id = target_user_id
      AND status = 'completed'
      AND overall_band IS NOT NULL
    GROUP BY topic
    ORDER BY count DESC
    LIMIT 20
  ) topic_stats;

  -- Upsert user_progress
  INSERT INTO user_progress (
    user_id,
    total_sessions,
    total_practice_minutes,
    avg_overall_band,
    avg_fluency_band,
    avg_lexical_band,
    avg_grammar_band,
    avg_pronunciation_band,
    band_history,
    topic_history,
    updated_at
  ) VALUES (
    target_user_id,
    v_total_sessions,
    v_total_minutes,
    v_avg_overall,
    v_avg_fluency,
    v_avg_lexical,
    v_avg_grammar,
    v_avg_pronunciation,
    v_band_history,
    v_topic_history,
    NOW()
  )
  ON CONFLICT (user_id) DO UPDATE SET
    total_sessions = EXCLUDED.total_sessions,
    total_practice_minutes = EXCLUDED.total_practice_minutes,
    avg_overall_band = EXCLUDED.avg_overall_band,
    avg_fluency_band = EXCLUDED.avg_fluency_band,
    avg_lexical_band = EXCLUDED.avg_lexical_band,
    avg_grammar_band = EXCLUDED.avg_grammar_band,
    avg_pronunciation_band = EXCLUDED.avg_pronunciation_band,
    band_history = EXCLUDED.band_history,
    topic_history = EXCLUDED.topic_history,
    updated_at = NOW();
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION update_user_progress IS 'Recalculates and updates user progress stats from completed sessions';

-- =====================================================
-- Function: get_student_analytics
-- Returns comprehensive analytics for a specific student
-- =====================================================
CREATE OR REPLACE FUNCTION get_student_analytics(student_id UUID)
RETURNS TABLE (
  total_sessions INTEGER,
  total_minutes INTEGER,
  avg_overall_band DECIMAL(2,1),
  avg_fluency_band DECIMAL(2,1),
  avg_lexical_band DECIMAL(2,1),
  avg_grammar_band DECIMAL(2,1),
  avg_pronunciation_band DECIMAL(2,1),
  sessions_this_week INTEGER,
  sessions_this_month INTEGER,
  current_streak INTEGER,
  longest_streak INTEGER,
  most_practiced_topic VARCHAR,
  weakest_criterion VARCHAR,
  strongest_criterion VARCHAR,
  recent_sessions JSONB
) AS $$
BEGIN
  RETURN QUERY
  WITH student_stats AS (
    SELECT
      COUNT(*) as total_sessions,
      COALESCE(SUM(s.duration_seconds) / 60, 0) as total_minutes,
      ROUND(AVG(s.overall_band), 1) as avg_overall,
      ROUND(AVG(s.fluency_band), 1) as avg_fluency,
      ROUND(AVG(s.lexical_band), 1) as avg_lexical,
      ROUND(AVG(s.grammar_band), 1) as avg_grammar,
      ROUND(AVG(s.pronunciation_band), 1) as avg_pronunciation,
      COUNT(*) FILTER (WHERE s.completed_at >= NOW() - INTERVAL '7 days') as week_count,
      COUNT(*) FILTER (WHERE s.completed_at >= NOW() - INTERVAL '30 days') as month_count
    FROM sessions s
    WHERE s.user_id = student_id
      AND s.status = 'completed'
      AND s.overall_band IS NOT NULL
  ),
  topic_stats AS (
    SELECT s.topic, COUNT(*) as count
    FROM sessions s
    WHERE s.user_id = student_id
      AND s.status = 'completed'
    GROUP BY s.topic
    ORDER BY count DESC
    LIMIT 1
  ),
  criterion_analysis AS (
    SELECT
      CASE
        WHEN AVG(s.fluency_band) = LEAST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Fluency and Coherence'
        WHEN AVG(s.lexical_band) = LEAST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Lexical Resource'
        WHEN AVG(s.grammar_band) = LEAST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Grammatical Range and Accuracy'
        ELSE 'Pronunciation'
      END as weakest,
      CASE
        WHEN AVG(s.fluency_band) = GREATEST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Fluency and Coherence'
        WHEN AVG(s.lexical_band) = GREATEST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Lexical Resource'
        WHEN AVG(s.grammar_band) = GREATEST(
          AVG(s.fluency_band), AVG(s.lexical_band),
          AVG(s.grammar_band), AVG(s.pronunciation_band)
        ) THEN 'Grammatical Range and Accuracy'
        ELSE 'Pronunciation'
      END as strongest
    FROM sessions s
    WHERE s.user_id = student_id
      AND s.status = 'completed'
      AND s.overall_band IS NOT NULL
  ),
  recent AS (
    SELECT jsonb_agg(
      jsonb_build_object(
        'id', s.id,
        'topic', s.topic,
        'completed_at', s.completed_at,
        'overall_band', s.overall_band,
        'duration_seconds', s.duration_seconds
      ) ORDER BY s.completed_at DESC
    ) as sessions
    FROM (
      SELECT id, topic, completed_at, overall_band, duration_seconds
      FROM sessions
      WHERE user_id = student_id
        AND status = 'completed'
      ORDER BY completed_at DESC
      LIMIT 10
    ) s
  ),
  progress_data AS (
    SELECT
      current_streak_days,
      longest_streak_days
    FROM user_progress
    WHERE user_id = student_id
  )
  SELECT
    ss.total_sessions,
    ss.total_minutes,
    ss.avg_overall,
    ss.avg_fluency,
    ss.avg_lexical,
    ss.avg_grammar,
    ss.avg_pronunciation,
    ss.week_count,
    ss.month_count,
    COALESCE(pd.current_streak_days, 0),
    COALESCE(pd.longest_streak_days, 0),
    COALESCE(ts.topic, 'N/A'),
    COALESCE(ca.weakest, 'N/A'),
    COALESCE(ca.strongest, 'N/A'),
    COALESCE(r.sessions, '[]'::jsonb)
  FROM student_stats ss
  CROSS JOIN recent r
  LEFT JOIN topic_stats ts ON true
  LEFT JOIN criterion_analysis ca ON true
  LEFT JOIN progress_data pd ON true;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_student_analytics IS 'Returns comprehensive analytics for a specific student';

-- =====================================================
-- Function: get_class_analytics
-- Returns aggregate analytics for an entire class
-- =====================================================
CREATE OR REPLACE FUNCTION get_class_analytics(class_uuid UUID)
RETURNS TABLE (
  total_students INTEGER,
  active_students INTEGER,
  total_sessions INTEGER,
  total_practice_minutes INTEGER,
  avg_class_band DECIMAL(2,1),
  sessions_this_week INTEGER,
  sessions_this_month INTEGER,
  top_performers JSONB,
  needs_attention JSONB,
  topic_distribution JSONB,
  band_distribution JSONB
) AS $$
BEGIN
  RETURN QUERY
  WITH class_students AS (
    SELECT ce.student_id
    FROM class_enrollments ce
    WHERE ce.class_id = class_uuid
      AND ce.status = 'active'
  ),
  class_stats AS (
    SELECT
      (SELECT COUNT(*) FROM class_students) as student_count,
      (SELECT COUNT(DISTINCT cs.student_id)
       FROM class_students cs
       JOIN sessions s ON s.user_id = cs.student_id
       WHERE s.completed_at >= NOW() - INTERVAL '7 days') as active_count,
      COUNT(*) as session_count,
      COALESCE(SUM(s.duration_seconds) / 60, 0) as total_minutes,
      ROUND(AVG(s.overall_band), 1) as avg_band,
      COUNT(*) FILTER (WHERE s.completed_at >= NOW() - INTERVAL '7 days') as week_sessions,
      COUNT(*) FILTER (WHERE s.completed_at >= NOW() - INTERVAL '30 days') as month_sessions
    FROM class_students cs
    JOIN sessions s ON s.user_id = cs.student_id
    WHERE s.status = 'completed'
      AND s.overall_band IS NOT NULL
  ),
  top_students AS (
    SELECT jsonb_agg(
      jsonb_build_object(
        'user_id', u.id,
        'full_name', u.full_name,
        'avg_band', avg_band,
        'total_sessions', session_count
      ) ORDER BY avg_band DESC
    ) as performers
    FROM (
      SELECT
        cs.student_id,
        ROUND(AVG(s.overall_band), 1) as avg_band,
        COUNT(*) as session_count
      FROM class_students cs
      JOIN sessions s ON s.user_id = cs.student_id
      WHERE s.status = 'completed'
        AND s.overall_band IS NOT NULL
      GROUP BY cs.student_id
      ORDER BY avg_band DESC
      LIMIT 5
    ) sub
    JOIN users u ON u.id = sub.student_id
  ),
  struggling_students AS (
    SELECT jsonb_agg(
      jsonb_build_object(
        'user_id', u.id,
        'full_name', u.full_name,
        'avg_band', avg_band,
        'last_session', last_session
      ) ORDER BY avg_band ASC
    ) as struggling
    FROM (
      SELECT
        cs.student_id,
        ROUND(AVG(s.overall_band), 1) as avg_band,
        MAX(s.completed_at) as last_session
      FROM class_students cs
      JOIN sessions s ON s.user_id = cs.student_id
      WHERE s.status = 'completed'
        AND s.overall_band IS NOT NULL
      GROUP BY cs.student_id
      HAVING AVG(s.overall_band) < 5.0 OR MAX(s.completed_at) < NOW() - INTERVAL '14 days'
      ORDER BY avg_band ASC
      LIMIT 5
    ) sub
    JOIN users u ON u.id = sub.student_id
  ),
  topic_dist AS (
    SELECT jsonb_agg(
      jsonb_build_object(
        'topic', topic,
        'count', count
      ) ORDER BY count DESC
    ) as topics
    FROM (
      SELECT s.topic, COUNT(*) as count
      FROM class_students cs
      JOIN sessions s ON s.user_id = cs.student_id
      WHERE s.status = 'completed'
      GROUP BY s.topic
      ORDER BY count DESC
      LIMIT 10
    ) sub
  ),
  band_dist AS (
    SELECT jsonb_agg(
      jsonb_build_object(
        'band_range', band_range,
        'count', count
      ) ORDER BY band_range
    ) as bands
    FROM (
      SELECT
        CASE
          WHEN s.overall_band < 4.0 THEN '0-3.5'
          WHEN s.overall_band < 5.0 THEN '4.0-4.5'
          WHEN s.overall_band < 6.0 THEN '5.0-5.5'
          WHEN s.overall_band < 7.0 THEN '6.0-6.5'
          WHEN s.overall_band < 8.0 THEN '7.0-7.5'
          ELSE '8.0-9.0'
        END as band_range,
        COUNT(*) as count
      FROM class_students cs
      JOIN sessions s ON s.user_id = cs.student_id
      WHERE s.status = 'completed'
        AND s.overall_band IS NOT NULL
      GROUP BY band_range
    ) sub
  )
  SELECT
    cstats.student_count,
    cstats.active_count,
    cstats.session_count,
    cstats.total_minutes,
    cstats.avg_band,
    cstats.week_sessions,
    cstats.month_sessions,
    COALESCE(ts.performers, '[]'::jsonb),
    COALESCE(ss.struggling, '[]'::jsonb),
    COALESCE(td.topics, '[]'::jsonb),
    COALESCE(bd.bands, '[]'::jsonb)
  FROM class_stats cstats
  CROSS JOIN top_students ts
  CROSS JOIN struggling_students ss
  CROSS JOIN topic_dist td
  CROSS JOIN band_dist bd;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_class_analytics IS 'Returns comprehensive analytics for an entire class';

-- =====================================================
-- Function: get_band_progression
-- Returns band score history over time
-- =====================================================
CREATE OR REPLACE FUNCTION get_band_progression(target_user_id UUID, days_back INTEGER DEFAULT 90)
RETURNS TABLE (
  date DATE,
  avg_overall_band DECIMAL(2,1),
  avg_fluency_band DECIMAL(2,1),
  avg_lexical_band DECIMAL(2,1),
  avg_grammar_band DECIMAL(2,1),
  avg_pronunciation_band DECIMAL(2,1),
  session_count INTEGER
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    DATE(s.completed_at) as session_date,
    ROUND(AVG(s.overall_band), 1) as avg_overall,
    ROUND(AVG(s.fluency_band), 1) as avg_fluency,
    ROUND(AVG(s.lexical_band), 1) as avg_lexical,
    ROUND(AVG(s.grammar_band), 1) as avg_grammar,
    ROUND(AVG(s.pronunciation_band), 1) as avg_pronunciation,
    COUNT(*)::INTEGER as count
  FROM sessions s
  WHERE s.user_id = target_user_id
    AND s.status = 'completed'
    AND s.overall_band IS NOT NULL
    AND s.completed_at >= NOW() - (days_back || ' days')::INTERVAL
  GROUP BY DATE(s.completed_at)
  ORDER BY session_date ASC;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_band_progression IS 'Returns daily band score averages over a specified time period';

-- =====================================================
-- Function: calculate_streak
-- Calculates current and longest streak for a user
-- =====================================================
CREATE OR REPLACE FUNCTION calculate_streak(target_user_id UUID)
RETURNS TABLE (
  current_streak INTEGER,
  longest_streak INTEGER
) AS $$
DECLARE
  v_current_streak INTEGER := 0;
  v_longest_streak INTEGER := 0;
  v_temp_streak INTEGER := 0;
  v_last_date DATE;
  v_current_date DATE;
BEGIN
  -- Get all distinct practice dates ordered
  FOR v_current_date IN
    SELECT DISTINCT DATE(completed_at)
    FROM sessions
    WHERE user_id = target_user_id
      AND status = 'completed'
    ORDER BY DATE(completed_at) DESC
  LOOP
    IF v_last_date IS NULL THEN
      -- First iteration
      IF v_current_date = CURRENT_DATE OR v_current_date = CURRENT_DATE - 1 THEN
        v_current_streak := 1;
        v_temp_streak := 1;
      END IF;
    ELSIF v_current_date = v_last_date - 1 THEN
      -- Consecutive day
      v_temp_streak := v_temp_streak + 1;
      IF v_current_streak > 0 THEN
        v_current_streak := v_current_streak + 1;
      END IF;
    ELSE
      -- Gap in streak
      IF v_temp_streak > v_longest_streak THEN
        v_longest_streak := v_temp_streak;
      END IF;
      v_temp_streak := 1;
      v_current_streak := 0;
    END IF;

    v_last_date := v_current_date;
  END LOOP;

  -- Final check for longest streak
  IF v_temp_streak > v_longest_streak THEN
    v_longest_streak := v_temp_streak;
  END IF;

  RETURN QUERY SELECT v_current_streak, v_longest_streak;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION calculate_streak IS 'Calculates current and longest practice streak in days';

-- =====================================================
-- Function: get_ielts_topics
-- Returns IELTS speaking topics organized by part
-- =====================================================
CREATE OR REPLACE FUNCTION get_ielts_topics()
RETURNS TABLE (
  ielts_part INTEGER,
  topics JSONB
) AS $$
BEGIN
  RETURN QUERY
  SELECT
    1 as part,
    jsonb_build_array(
      'Hometown', 'Family', 'Work/Study', 'Hobbies', 'Daily Routine',
      'Food', 'Transportation', 'Weather', 'Technology', 'Shopping'
    ) as topics
  UNION ALL
  SELECT
    2 as part,
    jsonb_build_array(
      'A person you admire', 'A memorable event', 'A place you visited',
      'A gift you received', 'A skill you learned', 'A book you read',
      'An achievement', 'A challenge you faced', 'A decision you made',
      'An item you own'
    ) as topics
  UNION ALL
  SELECT
    3 as part,
    jsonb_build_array(
      'Education system', 'Environmental issues', 'Technology impact',
      'Work-life balance', 'Social media effects', 'Cultural traditions',
      'Health and fitness', 'Economic development', 'Government policies',
      'Globalization'
    ) as topics
  ORDER BY part;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_ielts_topics IS 'Returns curated IELTS speaking topics organized by test part';

-- =====================================================
-- Success message
-- =====================================================
DO $$
BEGIN
  RAISE NOTICE 'Database functions created successfully!';
  RAISE NOTICE 'Functions: update_user_progress, get_student_analytics, get_class_analytics, get_band_progression, calculate_streak, get_ielts_topics';
END $$;
