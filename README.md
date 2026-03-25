# Grade Book Database System

A SQLite-backed grade book for tracking student grades across multiple courses.

## Requirements

- Python 3.10 or higher (uses `list[dict]` type hints)
- No external packages required (uses only the Python standard library)

## Files

| File | Description |
|---|---|
| `schema.sql` | DDL: CREATE TABLE statements, constraints, and indexes |
| `sample_data.sql` | INSERT statements for all sample data |
| `db.py` | Database connection factory and initialization |
| `queries.py` | All query and update functions (Tasks 4–12) |
| `main.py` | CLI demonstration of all tasks |

## Running the Demo

### Quick start (in-memory database, no files created)
```bash
python3 main.py
```

### Persist to a file
```bash
python3 main.py --db gradebook.db
```

### Reset and reload (wipes the file and reloads fresh sample data)
```bash
python3 main.py --db gradebook.db --reset
```

## Database Schema

### Entities and Relationships

```
Course ──< Category ──< Assignment ──< Score >── Student
  └──< Enrollment >── Student
```

| Table | Primary Key | Description |
|---|---|---|
| `Course` | `course_id` | One row per course offering (dept + number + semester + year) |
| `Student` | `student_id` | Students with first name, last name, email |
| `Enrollment` | `enrollment_id` | Many-to-many: Student ↔ Course |
| `Category` | `category_id` | Grading categories per course (e.g., Homework 20%) |
| `Assignment` | `assignment_id` | Individual assignments belonging to a category |
| `Score` | `score_id` | A student's score on one assignment |

**Key constraints:**
- `Enrollment(student_id, course_id)` — UNIQUE: one enrollment per student per course
- `Category(course_id, category_name)` — UNIQUE: no duplicate category names per course
- Category weights must sum to 100 per course (enforced in `queries.py`)
- `Score(student_id, assignment_id)` — UNIQUE: one score per student per assignment
- All foreign keys have `ON DELETE CASCADE`

## Grade Calculation

For each category with weight `W` and `N` assignments:

```
category_contribution = (SUM of earned scores) / (SUM of max scores) * W
final_grade = SUM of all category_contributions
```

This is a ratio-of-sums approach. Missing scores are treated as 0.

For **drop-lowest** (Task 12): the assignment with the lowest `score / max_score`
ratio is excluded from each category before computing the grade. Categories with
only one assignment are not affected.

## Sample Data Overview

- **3 courses**: CS 101, CS 301, MATH 201
- **8 students**: includes Bob McQuillan and David Quiroga (both have 'Q' in last name)
- Frank Foster has a missing score on HW3 (tests NULL handling)
- Eve Evans scored 100/100 on Participation (tests score capping in +2 tasks)

## Task Reference

| Task | Function in queries.py | Main.py section |
|---|---|---|
| 2–3 | `show_all_tables()` | TASK 2 & 3 |
| 4 | `assignment_stats()` | TASK 4 |
| 5 | `students_in_course()` | TASK 5 |
| 6 | `students_with_scores()` | TASK 6 |
| 7 | `add_assignment()` | TASK 7 |
| 8 | `update_category_weights()` | TASK 8 |
| 9 | `add_points_all()` | TASK 9 |
| 10 | `add_points_q_students()` | TASK 10 |
| 11 | `compute_grade()` | TASK 11 |
| 12 | `compute_grade_drop_lowest()` | TASK 12 |
