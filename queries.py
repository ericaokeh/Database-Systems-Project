"""
queries.py — All grade book query and update functions.

Each public function corresponds to one task in the project spec.
"""
import sqlite3
from typing import Optional


# ── Task 3: Assignment statistics ────────────────────────────────────────────

def assignment_stats(conn: sqlite3.Connection, assignment_id: int) -> dict:
    """Return average, highest, and lowest score for an assignment."""
    row = conn.execute(
        """
        SELECT
            a.assignment_name,
            AVG(s.score)  AS avg_score,
            MAX(s.score)  AS high_score,
            MIN(s.score)  AS low_score,
            COUNT(s.score) AS num_scores
        FROM Assignment a
        LEFT JOIN Score s ON a.assignment_id = s.assignment_id
        WHERE a.assignment_id = ?
        """,
        (assignment_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Assignment {assignment_id} not found.")
    return dict(row)


# ── Task 4: List students in a course ────────────────────────────────────────

def students_in_course(conn: sqlite3.Connection, course_id: int) -> list[dict]:
    """Return all students enrolled in a given course."""
    rows = conn.execute(
        """
        SELECT s.student_id, s.first_name, s.last_name, s.email
        FROM Student s
        JOIN Enrollment e ON s.student_id = e.student_id
        WHERE e.course_id = ?
        ORDER BY s.last_name, s.first_name
        """,
        (course_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# ── Task 5: Students with all scores ─────────────────────────────────────────

def students_with_scores(conn: sqlite3.Connection, course_id: int) -> list[dict]:
    """
    Return every student in a course with ALL their assignment scores.
    Assignments with no score appear as NULL.
    """
    rows = conn.execute(
        """
        SELECT
            s.student_id,
            s.first_name,
            s.last_name,
            c.category_name,
            a.assignment_id,
            a.assignment_name,
            a.max_score,
            sc.score
        FROM Enrollment e
        JOIN Student    s  ON e.student_id   = s.student_id
        JOIN Category   c  ON c.course_id    = e.course_id
        JOIN Assignment a  ON a.category_id  = c.category_id
        LEFT JOIN Score sc ON sc.student_id  = s.student_id
                          AND sc.assignment_id = a.assignment_id
        WHERE e.course_id = ?
        ORDER BY s.last_name, s.first_name, c.category_name, a.assignment_name
        """,
        (course_id,),
    ).fetchall()
    return [dict(r) for r in rows]


# ── Task 6: Add an assignment to a course ────────────────────────────────────

def add_assignment(
    conn: sqlite3.Connection,
    course_id: int,
    category_name: str,
    assignment_name: str,
    max_score: float,
) -> int:
    """
    Add an assignment to a named category within a course.
    Returns the new assignment_id.
    """
    cat = conn.execute(
        "SELECT category_id FROM Category WHERE course_id=? AND category_name=?",
        (course_id, category_name),
    ).fetchone()
    if cat is None:
        raise ValueError(f"Category '{category_name}' not found in course {course_id}.")

    cur = conn.execute(
        "INSERT INTO Assignment (category_id, assignment_name, max_score) VALUES (?,?,?)",
        (cat["category_id"], assignment_name, max_score),
    )
    conn.commit()
    return cur.lastrowid


# ── Task 7: Change category weights for a course ─────────────────────────────

def update_category_weights(
    conn: sqlite3.Connection, course_id: int, new_weights: dict[str, float]
) -> None:
    """
    Update category weights for a course.
    new_weights: {category_name: weight, ...}  — weights must sum to 100.
    """
    total = sum(new_weights.values())
    if abs(total - 100.0) > 0.01:
        raise ValueError(
            f"Weights must sum to 100. Got {total:.2f}."
        )
    with conn:  # atomic transaction
        for name, weight in new_weights.items():
            result = conn.execute(
                "UPDATE Category SET weight=? WHERE course_id=? AND category_name=?",
                (weight, course_id, name),
            )
            if result.rowcount == 0:
                raise ValueError(
                    f"Category '{name}' not found in course {course_id}."
                )


# ── Task 8: Add points to all students on an assignment ──────────────────────

def add_points_all(
    conn: sqlite3.Connection,
    assignment_id: int,
    points: float,
    cap: bool = True,
) -> int:
    """
    Add `points` to every score on an assignment.
    If cap=True, scores are capped at max_score.
    Returns the number of rows updated.
    """
    if cap:
        result = conn.execute(
            """
            UPDATE Score
            SET score = MIN(score + ?, (SELECT max_score FROM Assignment
                                        WHERE assignment_id = ?))
            WHERE assignment_id = ?
            """,
            (points, assignment_id, assignment_id),
        )
    else:
        result = conn.execute(
            "UPDATE Score SET score = score + ? WHERE assignment_id = ?",
            (points, assignment_id),
        )
    conn.commit()
    return result.rowcount


# ── Task 9: Add points only to students whose last name contains 'Q' ─────────

def add_points_q_students(
    conn: sqlite3.Connection,
    assignment_id: int,
    points: float,
    cap: bool = True,
) -> int:
    """
    Add `points` to scores for students whose last name contains 'Q' or 'q'.
    Returns the number of rows updated.
    """
    if cap:
        result = conn.execute(
            """
            UPDATE Score
            SET score = MIN(score + ?, (SELECT max_score FROM Assignment
                                        WHERE assignment_id = ?))
            WHERE assignment_id = ?
              AND student_id IN (
                  SELECT student_id FROM Student
                  WHERE last_name LIKE '%Q%' OR last_name LIKE '%q%'
              )
            """,
            (points, assignment_id, assignment_id),
        )
    else:
        result = conn.execute(
            """
            UPDATE Score
            SET score = score + ?
            WHERE assignment_id = ?
              AND student_id IN (
                  SELECT student_id FROM Student
                  WHERE last_name LIKE '%Q%' OR last_name LIKE '%q%'
              )
            """,
            (points, assignment_id),
        )
    conn.commit()
    return result.rowcount


# ── Task 10: Compute the grade for a student ─────────────────────────────────

def compute_grade(
    conn: sqlite3.Connection, student_id: int, course_id: int
) -> dict:
    """
    Compute the weighted grade for a student in a course.

    For each category:
        category_pct = (SUM of scores) / (SUM of max_scores) * weight

    Missing scores are treated as 0 (NULL → 0 via COALESCE).
    Returns a dict with per-category breakdown and final grade.
    """
    rows = conn.execute(
        """
        SELECT
            c.category_name,
            c.weight,
            SUM(COALESCE(sc.score, 0))   AS earned,
            SUM(a.max_score)              AS possible
        FROM Category   c
        JOIN Assignment a  ON a.category_id  = c.category_id
        LEFT JOIN Score sc ON sc.assignment_id = a.assignment_id
                          AND sc.student_id   = ?
        WHERE c.course_id = ?
        GROUP BY c.category_id
        ORDER BY c.category_name
        """,
        (student_id, course_id),
    ).fetchall()

    if not rows:
        raise ValueError(
            f"Student {student_id} is not enrolled in course {course_id}, "
            "or course has no assignments."
        )

    breakdown = []
    total_grade = 0.0
    for r in rows:
        if r["possible"] > 0:
            cat_pct = (r["earned"] / r["possible"]) * r["weight"]
        else:
            cat_pct = 0.0
        breakdown.append(
            {
                "category": r["category_name"],
                "weight": r["weight"],
                "earned": r["earned"],
                "possible": r["possible"],
                "contribution": round(cat_pct, 4),
            }
        )
        total_grade += cat_pct

    return {"breakdown": breakdown, "final_grade": round(total_grade, 4)}


# ── Task 11: Compute grade dropping the lowest score per category ─────────────

def compute_grade_drop_lowest(
    conn: sqlite3.Connection, student_id: int, course_id: int
) -> dict:
    """
    Compute the weighted grade, dropping the lowest-scoring assignment
    (by normalized score = score/max_score) from each category.

    If a category has only one assignment, nothing is dropped.
    Missing scores are treated as 0 for the purposes of identifying the lowest,
    but only assignments that HAVE a score entry can be dropped.
    If no scores exist in a category, contribution is 0.
    """
    # Fetch all assignments + scores for this student/course
    rows = conn.execute(
        """
        SELECT
            c.category_id,
            c.category_name,
            c.weight,
            a.assignment_id,
            a.max_score,
            COALESCE(sc.score, 0) AS score,
            (sc.score IS NOT NULL)  AS has_score
        FROM Category   c
        JOIN Assignment a  ON a.category_id  = c.category_id
        LEFT JOIN Score sc ON sc.assignment_id = a.assignment_id
                          AND sc.student_id   = ?
        WHERE c.course_id = ?
        ORDER BY c.category_id, (COALESCE(sc.score, 0) / a.max_score)
        """,
        (student_id, course_id),
    ).fetchall()

    if not rows:
        raise ValueError(
            f"Student {student_id} is not enrolled in course {course_id}, "
            "or course has no assignments."
        )

    # Group by category
    from collections import defaultdict

    categories: dict = defaultdict(list)
    meta: dict = {}
    for r in rows:
        cid = r["category_id"]
        meta[cid] = {"name": r["category_name"], "weight": r["weight"]}
        categories[cid].append(
            {
                "assignment_id": r["assignment_id"],
                "max_score": r["max_score"],
                "score": r["score"],
                "has_score": bool(r["has_score"]),
            }
        )

    breakdown = []
    total_grade = 0.0

    for cid, assignments in categories.items():
        # Sort by normalized score to find lowest
        scored = sorted(
            assignments,
            key=lambda x: x["score"] / x["max_score"],
        )

        # Drop lowest only if there is more than 1 assignment
        dropped_id = None
        if len(scored) > 1:
            dropped_id = scored[0]["assignment_id"]
            kept = scored[1:]
        else:
            kept = scored

        earned = sum(a["score"] for a in kept)
        possible = sum(a["max_score"] for a in kept)

        if possible > 0:
            cat_pct = (earned / possible) * meta[cid]["weight"]
        else:
            cat_pct = 0.0

        breakdown.append(
            {
                "category": meta[cid]["name"],
                "weight": meta[cid]["weight"],
                "earned": earned,
                "possible": possible,
                "dropped_assignment_id": dropped_id,
                "contribution": round(cat_pct, 4),
            }
        )
        total_grade += cat_pct

    breakdown.sort(key=lambda x: x["category"])
    return {"breakdown": breakdown, "final_grade": round(total_grade, 4)}


# ── Helpers for display ───────────────────────────────────────────────────────

def get_course_info(conn: sqlite3.Connection, course_id: int) -> Optional[dict]:
    row = conn.execute(
        "SELECT * FROM Course WHERE course_id=?", (course_id,)
    ).fetchone()
    return dict(row) if row else None


def get_student_info(conn: sqlite3.Connection, student_id: int) -> Optional[dict]:
    row = conn.execute(
        "SELECT * FROM Student WHERE student_id=?", (student_id,)
    ).fetchone()
    return dict(row) if row else None


def show_all_tables(conn: sqlite3.Connection) -> dict[str, list[dict]]:
    """Return all rows from every table as a dict of {table_name: [rows]}."""
    tables = [
        "Course", "Student", "Enrollment", "Category", "Assignment", "Score"
    ]
    result = {}
    for table in tables:
        rows = conn.execute(f"SELECT * FROM {table}").fetchall()
        result[table] = [dict(r) for r in rows]
    return result


def get_assignment_name(conn: sqlite3.Connection, assignment_id: int) -> str:
    row = conn.execute(
        "SELECT assignment_name FROM Assignment WHERE assignment_id=?",
        (assignment_id,),
    ).fetchone()
    return row["assignment_name"] if row else f"Assignment {assignment_id}"
