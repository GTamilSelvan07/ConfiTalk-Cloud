-- =====================================================
-- ConfiTalk Cloud - Seed Data
-- =====================================================
-- Sample data for development and testing

-- =====================================================
-- Clear existing data (for development only)
-- =====================================================
-- WARNING: Do not run in production!
TRUNCATE TABLE
  session_messages,
  sessions,
  user_progress,
  curriculum_assignments,
  curriculum_lessons,
  curricula,
  class_enrollments,
  classes,
  users,
  organizations
CASCADE;

-- =====================================================
-- Organizations
-- =====================================================
INSERT INTO organizations (id, name, slug, plan, settings) VALUES
  ('11111111-1111-1111-1111-111111111111', 'Demo Language School', 'demo-school', 'pro',
   '{"max_teachers": 10, "max_students": 500, "features": ["analytics", "custom_curricula"]}'),
  ('22222222-2222-2222-2222-222222222222', 'Global English Academy', 'global-academy', 'enterprise',
   '{"max_teachers": 50, "max_students": 2000, "features": ["analytics", "custom_curricula", "white_label", "api_access"]}');

-- =====================================================
-- Users (1 admin, 2 teachers, 10 students)
-- =====================================================

-- Admin
INSERT INTO users (id, clerk_id, email, full_name, role, organization_id) VALUES
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'clerk_admin_001', 'admin@confitalk.app', 'Admin User', 'admin', NULL);

-- Teachers
INSERT INTO users (id, clerk_id, email, full_name, avatar_url, role, organization_id) VALUES
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 'clerk_teacher_001', 'sarah.johnson@demo-school.com', 'Sarah Johnson',
   'https://i.pravatar.cc/150?img=1', 'teacher', '11111111-1111-1111-1111-111111111111'),
  ('cccccccc-cccc-cccc-cccc-cccccccccccc', 'clerk_teacher_002', 'michael.chen@demo-school.com', 'Michael Chen',
   'https://i.pravatar.cc/150?img=12', 'teacher', '11111111-1111-1111-1111-111111111111');

-- Students (diverse backgrounds and levels)
INSERT INTO users (id, clerk_id, email, full_name, avatar_url, role, organization_id, native_language, proficiency_level, cultural_region, coach_style) VALUES
  -- East Asian students
  ('10000000-0000-0000-0000-000000000001', 'clerk_student_001', 'li.wei@student.com', 'Li Wei',
   'https://i.pravatar.cc/150?img=33', 'student', '11111111-1111-1111-1111-111111111111',
   'zh', 'beginner', 'east_asian', 'supportive'),
  ('10000000-0000-0000-0000-000000000002', 'clerk_student_002', 'yuki.tanaka@student.com', 'Yuki Tanaka',
   'https://i.pravatar.cc/150?img=47', 'student', '11111111-1111-1111-1111-111111111111',
   'ja', 'intermediate', 'east_asian', 'academic'),
  ('10000000-0000-0000-0000-000000000003', 'clerk_student_003', 'kim.minjun@student.com', 'Kim Minjun',
   'https://i.pravatar.cc/150?img=52', 'student', '11111111-1111-1111-1111-111111111111',
   'ko', 'intermediate', 'east_asian', 'direct'),

  -- South Asian students
  ('10000000-0000-0000-0000-000000000004', 'clerk_student_004', 'priya.sharma@student.com', 'Priya Sharma',
   'https://i.pravatar.cc/150?img=45', 'student', '11111111-1111-1111-1111-111111111111',
   'hi', 'advanced', 'south_asian', 'energetic'),
  ('10000000-0000-0000-0000-000000000005', 'clerk_student_005', 'ahmed.hassan@student.com', 'Ahmed Hassan',
   'https://i.pravatar.cc/150?img=60', 'student', '11111111-1111-1111-1111-111111111111',
   'ar', 'beginner', 'middle_eastern', 'supportive'),

  -- Southeast Asian students
  ('10000000-0000-0000-0000-000000000006', 'clerk_student_006', 'nguyen.anh@student.com', 'Nguyen Anh',
   'https://i.pravatar.cc/150?img=28', 'student', '11111111-1111-1111-1111-111111111111',
   'vi', 'intermediate', 'southeast_asian', 'supportive'),
  ('10000000-0000-0000-0000-000000000007', 'clerk_student_007', 'siti.nurhaliza@student.com', 'Siti Nurhaliza',
   'https://i.pravatar.cc/150?img=26', 'student', '11111111-1111-1111-1111-111111111111',
   'id', 'beginner', 'southeast_asian', 'energetic'),

  -- Latin American students
  ('10000000-0000-0000-0000-000000000008', 'clerk_student_008', 'carlos.rodriguez@student.com', 'Carlos Rodriguez',
   'https://i.pravatar.cc/150?img=68', 'student', '11111111-1111-1111-1111-111111111111',
   'es', 'advanced', 'latin_american', 'direct'),
  ('10000000-0000-0000-0000-000000000009', 'clerk_student_009', 'maria.silva@student.com', 'Maria Silva',
   'https://i.pravatar.cc/150?img=38', 'student', '11111111-1111-1111-1111-111111111111',
   'pt', 'intermediate', 'latin_american', 'academic'),

  -- European student
  ('10000000-0000-0000-0000-000000000010', 'clerk_student_010', 'pierre.dubois@student.com', 'Pierre Dubois',
   'https://i.pravatar.cc/150?img=70', 'student', '11111111-1111-1111-1111-111111111111',
   'fr', 'advanced', 'european', 'academic');

-- =====================================================
-- Classes
-- =====================================================
INSERT INTO classes (id, teacher_id, organization_id, name, description, settings) VALUES
  ('c1111111-1111-1111-1111-111111111111', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '11111111-1111-1111-1111-111111111111',
   'Beginner IELTS Prep - Morning', 'Intensive beginner-level IELTS preparation focusing on foundational skills',
   '{"default_duration": 10, "target_band": 5.5, "schedule": "Mon/Wed/Fri 9:00 AM"}'),

  ('c2222222-2222-2222-2222-222222222222', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '11111111-1111-1111-1111-111111111111',
   'Intermediate IELTS Speaking', 'Intermediate speaking practice with focus on fluency and vocabulary',
   '{"default_duration": 15, "target_band": 6.5, "schedule": "Tue/Thu 10:00 AM"}'),

  ('c3333333-3333-3333-3333-333333333333', 'cccccccc-cccc-cccc-cccc-cccccccccccc', '11111111-1111-1111-1111-111111111111',
   'Advanced IELTS Mastery', 'Advanced students aiming for Band 7+ with academic focus',
   '{"default_duration": 20, "target_band": 7.5, "schedule": "Mon/Wed 2:00 PM"}');

-- =====================================================
-- Class Enrollments
-- =====================================================
INSERT INTO class_enrollments (class_id, student_id, status) VALUES
  -- Beginner class
  ('c1111111-1111-1111-1111-111111111111', '10000000-0000-0000-0000-000000000001', 'active'),
  ('c1111111-1111-1111-1111-111111111111', '10000000-0000-0000-0000-000000000005', 'active'),
  ('c1111111-1111-1111-1111-111111111111', '10000000-0000-0000-0000-000000000007', 'active'),

  -- Intermediate class
  ('c2222222-2222-2222-2222-222222222222', '10000000-0000-0000-0000-000000000002', 'active'),
  ('c2222222-2222-2222-2222-222222222222', '10000000-0000-0000-0000-000000000003', 'active'),
  ('c2222222-2222-2222-2222-222222222222', '10000000-0000-0000-0000-000000000006', 'active'),
  ('c2222222-2222-2222-2222-222222222222', '10000000-0000-0000-0000-000000000009', 'active'),

  -- Advanced class
  ('c3333333-3333-3333-3333-333333333333', '10000000-0000-0000-0000-000000000004', 'active'),
  ('c3333333-3333-3333-3333-333333333333', '10000000-0000-0000-0000-000000000008', 'active'),
  ('c3333333-3333-3333-3333-333333333333', '10000000-0000-0000-0000-000000000010', 'active');

-- =====================================================
-- Curricula
-- =====================================================
INSERT INTO curricula (id, creator_id, organization_id, title, description, is_public, settings) VALUES
  ('curr1111-1111-1111-1111-111111111111', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '11111111-1111-1111-1111-111111111111',
   'IELTS Part 1 - Personal Topics', 'Comprehensive coverage of IELTS Speaking Part 1 common topics',
   true, '{"level": "beginner-intermediate", "estimated_hours": 8, "tags": ["part1", "personal"]}'),

  ('curr2222-2222-2222-2222-222222222222', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '11111111-1111-1111-1111-111111111111',
   'IELTS Part 2 - Long Turn Mastery', 'Master the 2-minute individual long turn with structured practice',
   true, '{"level": "intermediate-advanced", "estimated_hours": 12, "tags": ["part2", "long_turn"]}'),

  ('curr3333-3333-3333-3333-333333333333', 'cccccccc-cccc-cccc-cccc-cccccccccccc', '11111111-1111-1111-1111-111111111111',
   'IELTS Part 3 - Discussion Skills', 'Develop critical thinking and discussion skills for Part 3',
   false, '{"level": "advanced", "estimated_hours": 10, "tags": ["part3", "discussion", "critical_thinking"]}');

-- =====================================================
-- Curriculum Lessons
-- =====================================================

-- Curriculum 1: IELTS Part 1 (8 lessons)
INSERT INTO curriculum_lessons (curriculum_id, order_index, title, topic, ielts_part, description, instructions, duration_minutes, resources) VALUES
  ('curr1111-1111-1111-1111-111111111111', 0, 'Hometown and Family', 'Family and Hometown', 1,
   'Practice describing your hometown, family members, and childhood memories',
   'Answer 4-5 questions about your family background and hometown. Aim for 30-45 second responses.',
   10, '[{"type": "pdf", "url": "/resources/part1-family.pdf", "title": "Common Family Questions"}]'),

  ('curr1111-1111-1111-1111-111111111111', 1, 'Work and Study', 'Work/Study', 1,
   'Discuss your occupation, studies, and future career goals',
   'Practice answering questions about your current work or studies with clear explanations.',
   10, '[{"type": "video", "url": "https://youtube.com/watch?v=example", "title": "Sample Answers"}]'),

  ('curr1111-1111-1111-1111-111111111111', 2, 'Hobbies and Interests', 'Hobbies', 1,
   'Talk about your free time activities, hobbies, and interests',
   'Describe hobbies using present simple and present continuous tenses.',
   10, '[]'),

  ('curr1111-1111-1111-1111-111111111111', 3, 'Daily Routine', 'Daily Life', 1,
   'Describe your typical day and daily routines',
   'Use time expressions and sequencing words to describe your routine.',
   10, '[]'),

  ('curr1111-1111-1111-1111-111111111111', 4, 'Food and Cooking', 'Food', 1,
   'Discuss food preferences, cooking habits, and traditional dishes',
   'Practice vocabulary related to food and cooking methods.',
   10, '[{"type": "pdf", "url": "/resources/food-vocabulary.pdf", "title": "Food Vocabulary List"}]'),

  ('curr1111-1111-1111-1111-111111111111', 5, 'Transportation', 'Transportation', 1,
   'Talk about transportation methods and travel experiences',
   'Compare different transportation methods and discuss advantages.',
   10, '[]'),

  ('curr1111-1111-1111-1111-111111111111', 6, 'Technology in Daily Life', 'Technology', 1,
   'Discuss how you use technology and social media',
   'Practice present perfect tense when discussing technology experience.',
   10, '[]'),

  ('curr1111-1111-1111-1111-111111111111', 7, 'Weather and Seasons', 'Weather', 1,
   'Describe weather patterns and seasonal preferences',
   'Use descriptive adjectives and comparatives to discuss weather.',
   10, '[]');

-- Curriculum 2: IELTS Part 2 (6 lessons)
INSERT INTO curriculum_lessons (curriculum_id, order_index, title, topic, ielts_part, description, instructions, duration_minutes, resources) VALUES
  ('curr2222-2222-2222-2222-222222222222', 0, 'Describing a Person', 'A person you admire', 2,
   'Learn to describe people using rich vocabulary and past tenses',
   'Prepare a 2-minute talk about someone you admire. Use the cue card structure.',
   15, '[{"type": "pdf", "url": "/resources/part2-person.pdf", "title": "Person Description Framework"}]'),

  ('curr2222-2222-2222-2222-222222222222', 1, 'Memorable Events', 'A memorable event', 2,
   'Narrate past events with detailed descriptions',
   'Tell a story about a memorable event using past tenses and linking words.',
   15, '[]'),

  ('curr2222-2222-2222-2222-222222222222', 2, 'Places and Locations', 'A place you visited', 2,
   'Describe locations using vivid sensory details',
   'Practice location vocabulary and present/past tenses for describing places.',
   15, '[]'),

  ('curr2222-2222-2222-2222-222222222222', 3, 'Objects and Possessions', 'An item you own', 2,
   'Discuss possessions and their significance',
   'Describe an important object and explain why it matters to you.',
   15, '[]'),

  ('curr2222-2222-2222-2222-222222222222', 4, 'Skills and Achievements', 'A skill you learned', 2,
   'Talk about learning experiences and achievements',
   'Use past tenses and sequencing to describe how you learned something.',
   15, '[{"type": "video", "url": "https://youtube.com/watch?v=example2", "title": "Band 8 Sample"}]'),

  ('curr2222-2222-2222-2222-222222222222', 5, 'Future Plans', 'A goal you have', 2,
   'Discuss future aspirations and plans',
   'Use future forms (will, going to, present continuous) to discuss goals.',
   15, '[]');

-- Curriculum 3: IELTS Part 3 (5 lessons)
INSERT INTO curriculum_lessons (curriculum_id, order_index, title, topic, ielts_part, description, instructions, duration_minutes, resources) VALUES
  ('curr3333-3333-3333-3333-333333333333', 0, 'Education Systems', 'Education', 3,
   'Discuss education trends, policies, and future developments',
   'Practice giving opinions, comparing systems, and predicting future changes.',
   20, '[{"type": "pdf", "url": "/resources/part3-education.pdf", "title": "Discussion Questions"}]'),

  ('curr3333-3333-3333-3333-333333333333', 1, 'Environmental Issues', 'Environment', 3,
   'Analyze environmental challenges and solutions',
   'Use conditional sentences and modal verbs to discuss environmental topics.',
   20, '[]'),

  ('curr3333-3333-3333-3333-333333333333', 2, 'Technology and Society', 'Technology impact', 3,
   'Evaluate the impact of technology on modern society',
   'Practice speculating, hypothesizing, and analyzing cause-effect relationships.',
   20, '[]'),

  ('curr3333-3333-3333-3333-333333333333', 3, 'Work-Life Balance', 'Work and lifestyle', 3,
   'Debate work culture and quality of life issues',
   'Give balanced arguments and support opinions with examples.',
   20, '[]'),

  ('curr3333-3333-3333-3333-333333333333', 4, 'Globalization', 'Globalization', 3,
   'Discuss the effects of globalization on culture and economy',
   'Practice advanced vocabulary and complex sentence structures.',
   20, '[{"type": "pdf", "url": "/resources/advanced-vocabulary.pdf", "title": "C1/C2 Vocabulary"}]');

-- =====================================================
-- Curriculum Assignments
-- =====================================================
INSERT INTO curriculum_assignments (curriculum_id, class_id, assigned_by, due_date) VALUES
  ('curr1111-1111-1111-1111-111111111111', 'c1111111-1111-1111-1111-111111111111', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
   NOW() + INTERVAL '30 days'),
  ('curr2222-2222-2222-2222-222222222222', 'c2222222-2222-2222-2222-222222222222', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
   NOW() + INTERVAL '45 days'),
  ('curr3333-3333-3333-3333-333333333333', 'c3333333-3333-3333-3333-333333333333', 'cccccccc-cccc-cccc-cccc-cccccccccccc',
   NOW() + INTERVAL '60 days');

-- =====================================================
-- Sample Sessions with Evaluations
-- =====================================================

-- Li Wei (Beginner, Chinese) - Recent session
INSERT INTO sessions (id, user_id, class_id, lesson_id, topic, ielts_part, status, started_at, completed_at, duration_seconds, word_count,
  overall_band, fluency_band, lexical_band, grammar_band, pronunciation_band, evaluation_method,
  transcript, feedback, metadata) VALUES
  ('sess1111-1111-1111-1111-111111111111', '10000000-0000-0000-0000-000000000001',
   'c1111111-1111-1111-1111-111111111111', 'curr1111-1111-1111-1111-111111111111',
   'Family and Hometown', 1, 'completed',
   NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days' + INTERVAL '8 minutes', 480, 145,
   4.5, 4.0, 4.5, 4.5, 5.0, 'llm_enhanced',
   'I come from Beijing. It is big city in China. I live there with my family. My father is teacher and my mother work in hospital. I have one younger brother. We live in apartment near city center. Beijing has many interesting place like Forbidden City and Summer Palace. Weather in Beijing is very different in summer and winter.',
   '{"strengths": ["Clear pronunciation", "Good basic vocabulary", "Confident delivery"], "weaknesses": ["Article usage (a/an/the)", "Subject-verb agreement", "Limited complex sentences"], "suggestions": ["Practice articles with common nouns", "Use present simple correctly", "Try adding more descriptive details"]}',
   '{"language_ratio": {"english": 60, "chinese": 40}, "cultural_context": "east_asian"}');

-- Yuki Tanaka (Intermediate, Japanese) - 5 days ago
INSERT INTO sessions (id, user_id, class_id, lesson_id, topic, ielts_part, status, started_at, completed_at, duration_seconds, word_count,
  overall_band, fluency_band, lexical_band, grammar_band, pronunciation_band, evaluation_method,
  transcript, feedback, metadata) VALUES
  ('sess2222-2222-2222-2222-222222222222', '10000000-0000-0000-0000-000000000002',
   'c2222222-2222-2222-2222-222222222222', NULL,
   'Technology in Daily Life', 1, 'completed',
   NOW() - INTERVAL '5 days', NOW() - INTERVAL '5 days' + INTERVAL '12 minutes', 720, 289,
   6.0, 6.0, 6.0, 6.0, 6.0, 'llm_enhanced',
   'Technology plays a significant role in my daily life. I use my smartphone constantly for various purposes, such as communication, entertainment, and work. Social media apps like Instagram and LINE help me stay connected with friends and family. I also rely on technology for online shopping and banking, which makes life more convenient. However, I sometimes feel that I spend too much time on my devices.',
   '{"strengths": ["Good fluency with minimal hesitation", "Wide range of vocabulary", "Clear organization of ideas"], "weaknesses": ["Some repetitive language patterns", "Could use more complex structures", "Pronunciation of TH sounds"], "suggestions": ["Practice consonant clusters", "Use more conditionals and relative clauses", "Expand vocabulary for nuanced expressions"]}',
   '{"language_ratio": {"english": 80, "japanese": 20}}');

-- Priya Sharma (Advanced, Hindi) - Last week
INSERT INTO sessions (id, user_id, class_id, lesson_id, topic, ielts_part, status, started_at, completed_at, duration_seconds, word_count,
  overall_band, fluency_band, lexical_band, grammar_band, pronunciation_band, evaluation_method,
  transcript, feedback, metadata) VALUES
  ('sess3333-3333-3333-3333-333333333333', '10000000-0000-0000-0000-000000000004',
   'c3333333-3333-3333-3333-333333333333', NULL,
   'Environmental Issues', 3, 'completed',
   NOW() - INTERVAL '7 days', NOW() - INTERVAL '7 days' + INTERVAL '15 minutes', 900, 412,
   7.5, 7.5, 7.5, 7.5, 7.5, 'llm_enhanced',
   'Environmental degradation is undoubtedly one of the most pressing challenges facing humanity today. The root causes are multifaceted, ranging from industrial pollution to deforestation and unsustainable consumption patterns. Governments have a crucial role to play in implementing stringent regulations and providing incentives for green technologies. However, individual responsibility is equally important. If we all made conscious choices about our consumption habits and carbon footprint, the cumulative impact could be substantial. That said, systemic change requires coordination at both local and global levels.',
   '{"strengths": ["Excellent fluency and coherence", "Sophisticated vocabulary usage", "Complex grammatical structures", "Clear argumentation"], "weaknesses": ["Minor accent variations", "Could incorporate more examples"], "suggestions": ["Continue practicing with abstract topics", "Work on linking ideas even more smoothly", "Great job overall!"]}',
   '{"language_ratio": {"english": 100, "hindi": 0}}');

-- Additional sessions for other students (abbreviated for brevity)
INSERT INTO sessions (user_id, class_id, topic, ielts_part, status, started_at, completed_at, duration_seconds, word_count,
  overall_band, fluency_band, lexical_band, grammar_band, pronunciation_band, evaluation_method, transcript) VALUES

  ('10000000-0000-0000-0000-000000000003', 'c2222222-2222-2222-2222-222222222222',
   'Hobbies', 1, 'completed', NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days' + INTERVAL '10 minutes',
   600, 198, 5.5, 5.5, 5.5, 5.5, 5.5, 'heuristic',
   'In my free time, I enjoy playing basketball and watching movies. I usually play basketball on weekends with my friends...'),

  ('10000000-0000-0000-0000-000000000005', 'c1111111-1111-1111-1111-111111111111',
   'Daily Routine', 1, 'completed', NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day' + INTERVAL '7 minutes',
   420, 112, 4.0, 3.5, 4.0, 4.0, 4.5, 'heuristic',
   'Every day I wake up at 7 o clock. Then I eat breakfast. After that I go to work. I work in office...'),

  ('10000000-0000-0000-0000-000000000006', 'c2222222-2222-2222-2222-222222222222',
   'Food and Cooking', 1, 'completed', NOW() - INTERVAL '4 days', NOW() - INTERVAL '4 days' + INTERVAL '11 minutes',
   660, 223, 5.5, 5.0, 6.0, 5.5, 5.5, 'heuristic',
   'I really love Vietnamese food, especially pho and banh mi. My mother taught me how to cook traditional dishes...'),

  ('10000000-0000-0000-0000-000000000008', 'c3333333-3333-3333-3333-333333333333',
   'Education Systems', 3, 'completed', NOW() - INTERVAL '6 days', NOW() - INTERVAL '6 days' + INTERVAL '18 minutes',
   1080, 467, 7.0, 7.0, 7.5, 7.0, 6.5, 'llm_enhanced',
   'Education systems vary significantly across countries. In Latin America, we face challenges such as limited resources...'),

  ('10000000-0000-0000-0000-000000000010', 'c3333333-3333-3333-3333-333333333333',
   'Work-Life Balance', 3, 'completed', NOW() - INTERVAL '8 days', NOW() - INTERVAL '8 days' + INTERVAL '16 minutes',
   960, 398, 7.5, 7.5, 8.0, 7.5, 7.0, 'llm_enhanced',
   'The concept of work-life balance has evolved considerably in recent years. In France, we have the 35-hour work week...');

-- Trigger progress updates for all students
SELECT update_user_progress(id) FROM users WHERE role = 'student';

-- =====================================================
-- Session Messages (Sample conversation for Li Wei's session)
-- =====================================================
INSERT INTO session_messages (session_id, role, content, phase) VALUES
  ('sess1111-1111-1111-1111-111111111111', 'assistant',
   '[EN]Hello Li Wei! Welcome to today''s practice session.[/EN] [ZH]你好！欢迎来到今天的练习课。[/ZH] [EN]Today we''ll talk about your family and hometown.[/EN] [ZH]今天我们来聊聊你的家人和家乡。[/ZH]',
   'intro'),

  ('sess1111-1111-1111-1111-111111111111', 'user',
   'Hello! I am ready to practice.',
   'intro'),

  ('sess1111-1111-1111-1111-111111111111', 'assistant',
   '[EN]Great! Let''s start with some brainstorming.[/EN] [ZH]很好！我们先来做一些头脑风暴。[/ZH] [EN]Can you tell me a bit about your family?[/EN]',
   'brainstorm'),

  ('sess1111-1111-1111-1111-111111111111', 'user',
   'I have mother, father, and one brother.',
   'brainstorm'),

  ('sess1111-1111-1111-1111-111111111111', 'assistant',
   '[EN]Excellent start![/EN] [ZH]开始得很好！[/ZH] [EN]Remember to use articles: "I have A mother, A father..."[/EN] [ZH]记得用冠词："I have A mother, A father..."[/ZH]',
   'learn'),

  ('sess1111-1111-1111-1111-111111111111', 'user',
   'I come from Beijing. It is big city in China. I live there with my family...',
   'speak'),

  ('sess1111-1111-1111-1111-111111111111', 'assistant',
   '[EN]Well done, Li Wei![/EN] [ZH]做得很好，Li Wei！[/ZH] [EN]You spoke for a good amount of time with clear pronunciation.[/EN] [ZH]你说得很清楚，时间也够长。[/ZH]',
   'feedback');

-- =====================================================
-- Success message
-- =====================================================
DO $$
BEGIN
  RAISE NOTICE '====================================';
  RAISE NOTICE 'Seed data created successfully!';
  RAISE NOTICE '====================================';
  RAISE NOTICE 'Organizations: 2';
  RAISE NOTICE 'Users: 1 admin, 2 teachers, 10 students';
  RAISE NOTICE 'Classes: 3';
  RAISE NOTICE 'Curricula: 3 (with 19 total lessons)';
  RAISE NOTICE 'Sessions: 10 completed sessions with evaluations';
  RAISE NOTICE '====================================';
  RAISE NOTICE 'Login credentials (Clerk IDs):';
  RAISE NOTICE '  Admin: clerk_admin_001';
  RAISE NOTICE '  Teacher 1: clerk_teacher_001 (Sarah Johnson)';
  RAISE NOTICE '  Teacher 2: clerk_teacher_002 (Michael Chen)';
  RAISE NOTICE '  Students: clerk_student_001 through clerk_student_010';
  RAISE NOTICE '====================================';
END $$;
