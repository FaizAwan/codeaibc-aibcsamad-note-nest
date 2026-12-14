-- Optional demo data (SQLite dialect). The app already seeds a demo user;
-- run these inserts manually if you want sample content for user 1.
INSERT OR IGNORE INTO subjects (id, user_id, name, color) VALUES
  (1, 1, 'Biology', '#0d9488'),
  (2, 1, 'Mathematics', '#4f46e5'),
  (3, 1, 'History', '#f59e0b');
INSERT OR IGNORE INTO notes (id, user_id, subject_id, title, content, tags, pinned) VALUES
  (1, 1, 1, 'Cell respiration', 'Glycolysis happens in the cytoplasm; Krebs cycle in the mitochondrial matrix.', 'exam,chapter-4', 1),
  (2, 1, 2, 'Quadratic formula', 'x = (-b ± sqrt(b^2 - 4ac)) / 2a. Discriminant > 0 means two real roots.', 'algebra');
INSERT OR IGNORE INTO tasks (id, user_id, subject_id, title, kind, priority, status, due_date) VALUES
  (1, 1, 1, 'Lab report: enzymes', 'assignment', 'high', 'pending', date('now', '+3 day')),
  (2, 1, 2, 'Practice set 7.2', 'task', 'medium', 'pending', date('now', '+1 day'));
INSERT OR IGNORE INTO study_sessions (id, user_id, subject_id, session_date, minutes, note) VALUES
  (1, 1, 1, date('now', '-1 day'), 90, 'Chapter 4 review'),
  (2, 1, 2, date('now'), 45, 'Quadratics practice');