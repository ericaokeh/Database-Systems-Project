-- ============================================================
-- Grade Book Database Schema
-- ============================================================

PRAGMA foreign_keys = ON;

-- Course table: one row per course offering
CREATE TABLE IF NOT EXISTS Course (
    course_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    department      TEXT    NOT NULL,
    course_number   TEXT    NOT NULL,
    course_name     TEXT    NOT NULL,
    semester        TEXT    NOT NULL CHECK (semester IN ('Fall', 'Spring', 'Summer')),
    year            INTEGER NOT NULL CHECK (year > 1900),
    UNIQUE (department, course_number, semester, year)
);

-- Student table
CREATE TABLE IF NOT EXISTS Student (
    student_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name  TEXT    NOT NULL,
    last_name   TEXT    NOT NULL,
    email       TEXT    UNIQUE NOT NULL
);

-- Enrollment: many-to-many between Student and Course
CREATE TABLE IF NOT EXISTS Enrollment (
    enrollment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL REFERENCES Student(student_id) ON DELETE CASCADE,
    course_id       INTEGER NOT NULL REFERENCES Course(course_id)   ON DELETE CASCADE,
    UNIQUE (student_id, course_id)
);

-- Category: grading categories per course (e.g., Homework, Tests)
-- The sum of weight for all categories in a course must equal 100.
-- This constraint is enforced at the application layer.
CREATE TABLE IF NOT EXISTS Category (
    category_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id       INTEGER NOT NULL REFERENCES Course(course_id) ON DELETE CASCADE,
    category_name   TEXT    NOT NULL,
    weight          REAL    NOT NULL CHECK (weight > 0 AND weight <= 100),
    UNIQUE (course_id, category_name)
);

-- Assignment: individual assignments belonging to a category
CREATE TABLE IF NOT EXISTS Assignment (
    assignment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id     INTEGER NOT NULL REFERENCES Category(category_id) ON DELETE CASCADE,
    assignment_name TEXT    NOT NULL,
    max_score       REAL    NOT NULL CHECK (max_score > 0),
    UNIQUE (category_id, assignment_name)
);

-- Score: a student's score on a specific assignment
CREATE TABLE IF NOT EXISTS Score (
    score_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL REFERENCES Student(student_id)   ON DELETE CASCADE,
    assignment_id   INTEGER NOT NULL REFERENCES Assignment(assignment_id) ON DELETE CASCADE,
    score           REAL    NOT NULL CHECK (score >= 0),
    UNIQUE (student_id, assignment_id)
);

-- Indexes for common lookup patterns
CREATE INDEX IF NOT EXISTS idx_enrollment_course   ON Enrollment(course_id);
CREATE INDEX IF NOT EXISTS idx_enrollment_student  ON Enrollment(student_id);
CREATE INDEX IF NOT EXISTS idx_category_course     ON Category(course_id);
CREATE INDEX IF NOT EXISTS idx_assignment_category ON Assignment(category_id);
CREATE INDEX IF NOT EXISTS idx_score_student       ON Score(student_id);
CREATE INDEX IF NOT EXISTS idx_score_assignment    ON Score(assignment_id);
