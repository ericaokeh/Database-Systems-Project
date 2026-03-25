-- ============================================================
-- Sample Data for Grade Book
-- ============================================================

-- Courses
INSERT INTO Course (department, course_number, course_name, semester, year) VALUES
    ('CS',   '101', 'Intro to Computer Science', 'Fall',   2024),
    ('CS',   '301', 'Database Systems',           'Fall',   2024),
    ('MATH', '201', 'Calculus II',                'Spring', 2024);

-- Students (includes 2 with 'Q' in last name for Task 9)
INSERT INTO Student (first_name, last_name, email) VALUES
    ('Alice',   'Anderson',  'alice.anderson@uni.edu'),
    ('Bob',     'McQuillan', 'bob.mcquillan@uni.edu'),   -- Q in last name
    ('Carol',   'Chen',      'carol.chen@uni.edu'),
    ('David',   'Quiroga',   'david.quiroga@uni.edu'),   -- Q in last name
    ('Eve',     'Evans',     'eve.evans@uni.edu'),
    ('Frank',   'Foster',    'frank.foster@uni.edu'),
    ('Grace',   'Green',     'grace.green@uni.edu'),
    ('Henry',   'Hill',      'henry.hill@uni.edu');

-- Enrollments
-- CS101: all 8 students
INSERT INTO Enrollment (student_id, course_id) VALUES
    (1, 1), (2, 1), (3, 1), (4, 1),
    (5, 1), (6, 1), (7, 1), (8, 1);

-- CS301: 5 students (Alice and Bob also in CS101 → multi-course students)
INSERT INTO Enrollment (student_id, course_id) VALUES
    (1, 2), (2, 2), (3, 2), (4, 2), (5, 2);

-- MATH201: 4 students
INSERT INTO Enrollment (student_id, course_id) VALUES
    (5, 3), (6, 3), (7, 3), (8, 3);

-- ── Categories ───────────────────────────────────────────────
-- CS101: Participation 10%, Homework 20%, Tests 50%, Projects 20%
INSERT INTO Category (course_id, category_name, weight) VALUES
    (1, 'Participation', 10),
    (1, 'Homework',      20),
    (1, 'Tests',         50),
    (1, 'Projects',      20);

-- CS301: Homework 30%, Tests 40%, Projects 30%
INSERT INTO Category (course_id, category_name, weight) VALUES
    (2, 'Homework', 30),
    (2, 'Tests',    40),
    (2, 'Projects', 30);

-- MATH201: Quizzes 50%, Exams 50%
INSERT INTO Category (course_id, category_name, weight) VALUES
    (3, 'Quizzes', 50),
    (3, 'Exams',   50);

-- ── Assignments ──────────────────────────────────────────────
-- CS101 Participation (category_id=1): 1 assignment
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (1, 'Participation Grade', 100);

-- CS101 Homework (category_id=2): 3 assignments (varying max_score)
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (2, 'HW1', 100),
    (2, 'HW2', 100),
    (2, 'HW3',  50);

-- CS101 Tests (category_id=3): 2 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (3, 'Midterm', 100),
    (3, 'Final',   100);

-- CS101 Projects (category_id=4): 2 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (4, 'Project 1', 100),
    (4, 'Project 2', 100);

-- CS301 Homework (category_id=5): 2 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (5, 'HW1', 100),
    (5, 'HW2', 100);

-- CS301 Tests (category_id=6): 2 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (6, 'Midterm', 100),
    (6, 'Final',   100);

-- CS301 Projects (category_id=7): 1 assignment
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (7, 'Term Project', 200);

-- MATH201 Quizzes (category_id=8): 3 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (8, 'Quiz 1', 20),
    (8, 'Quiz 2', 20),
    (8, 'Quiz 3', 20);

-- MATH201 Exams (category_id=9): 2 assignments
INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES
    (9, 'Exam 1', 100),
    (9, 'Exam 2', 100);

-- ── Scores ───────────────────────────────────────────────────
-- CS101 assignment IDs:
--   1=Participation Grade, 2=HW1, 3=HW2, 4=HW3, 5=Midterm, 6=Final
--   7=Project 1, 8=Project 2

-- Alice (student 1) — strong student
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (1,1,95), (1,2,90), (1,3,88), (1,4,45), (1,5,92), (1,6,95), (1,7,88), (1,8,91);

-- Bob McQuillan (student 2) — Q student, average
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (2,1,75), (2,2,70), (2,3,65), (2,4,30), (2,5,68), (2,6,72), (2,7,70), (2,8,75);

-- Carol (student 3)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (3,1,85), (3,2,80), (3,3,82), (3,4,40), (3,5,78), (3,6,80), (3,7,76), (3,8,79);

-- David Quiroga (student 4) — Q student, below average
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (4,1,60), (4,2,55), (4,3,58), (4,4,22), (4,5,50), (4,6,55), (4,7,52), (4,8,58);

-- Eve (student 5)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (5,1,100), (5,2,95), (5,3,98), (5,4,50), (5,5,96), (5,6,99), (5,7,94), (5,8,97);

-- Frank (student 6) — missing score on HW3 (no row for assignment_id=4)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (6,1,70), (6,2,65), (6,3,68), (6,5,62), (6,6,70), (6,7,60), (6,8,65);

-- Grace (student 7)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (7,1,88), (7,2,83), (7,3,85), (7,4,42), (7,5,80), (7,6,84), (7,7,82), (7,8,86);

-- Henry (student 8) — low scorer
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (8,1,50), (8,2,45), (8,3,48), (8,4,18), (8,5,40), (8,6,45), (8,7,42), (8,8,50);

-- CS301 scores (assignment IDs 9=HW1, 10=HW2, 11=Midterm, 12=Final, 13=Term Project)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (1,9,88), (1,10,92), (1,11,90), (1,12,93), (1,13,185),
    (2,9,72), (2,10,68), (2,11,65), (2,12,70), (2,13,140),
    (3,9,78), (3,10,80), (3,11,75), (3,12,77), (3,13,155),
    (4,9,55), (4,10,60), (4,11,52), (4,12,58), (4,13,110),
    (5,9,95), (5,10,97), (5,11,94), (5,12,96), (5,13,195);

-- MATH201 scores (assignment IDs 14=Quiz1, 15=Quiz2, 16=Quiz3, 17=Exam1, 18=Exam2)
INSERT INTO Score (student_id, assignment_id, score) VALUES
    (5,14,18), (5,15,20), (5,16,17), (5,17,90), (5,18,92),
    (6,14,15), (6,15,16), (6,16,14), (6,17,72), (6,18,68),
    (7,14,19), (7,15,18), (7,16,20), (7,17,85), (7,18,88),
    (8,14,12), (8,15,10), (8,16,11), (8,17,55), (8,18,60);
