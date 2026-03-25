#!/usr/bin/env python3
"""
main.py — Grade Book demonstration CLI.

Usage:
    python main.py                     # uses in-memory SQLite (fresh each run)
    python main.py --db gradebook.db   # persists to a file
    python main.py --db gradebook.db --reset  # wipe and reload sample data
"""
import argparse
import os
import sys

import db as database
import queries as q


# ── Formatting helpers ────────────────────────────────────────────────────────

SEP = "─" * 70


def header(title: str) -> None:
    print(f"\n{'═'*70}")
    print(f"  {title}")
    print(f"{'═'*70}")


def section(title: str) -> None:
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def print_table(rows: list[dict], title: str = "") -> None:
    if title:
        print(f"\n  [{title}]")
    if not rows:
        print("  (no rows)")
        return
    keys = list(rows[0].keys())
    col_widths = {k: max(len(str(k)), max(len(str(r[k])) for r in rows)) for k in keys}
    fmt = "  " + "  ".join(f"{{:<{col_widths[k]}}}" for k in keys)
    print(fmt.format(*keys))
    print("  " + "  ".join("-" * col_widths[k] for k in keys))
    for row in rows:
        print(fmt.format(*[str(row[k]) if row[k] is not None else "NULL" for k in keys]))


# ── Main demo ─────────────────────────────────────────────────────────────────

def run_demo(conn) -> None:

    # ── Task 2 & 3: Show all tables ──────────────────────────────────────────
    header("TASK 2 & 3 — Created Tables with Sample Data")
    all_tables = q.show_all_tables(conn)
    for table_name, rows in all_tables.items():
        print_table(rows, title=table_name)

    # ── Task 4: Assignment statistics ────────────────────────────────────────
    header("TASK 4 — Average / Highest / Lowest Score for an Assignment")
    for asgn_id in [5, 6, 2]:   # CS101 Midterm, Final, HW1
        stats = q.assignment_stats(conn, asgn_id)
        asgn_name = q.get_assignment_name(conn, asgn_id)
        print(f"\n  Assignment #{asgn_id}: {asgn_name}")
        print(f"    Students scored : {stats['num_scores']}")
        print(f"    Average         : {stats['avg_score']:.2f}")
        print(f"    Highest         : {stats['high_score']}")
        print(f"    Lowest          : {stats['low_score']}")

    # SQL used
    print("\n  SQL:")
    print("""
    SELECT a.assignment_name,
           AVG(s.score)   AS avg_score,
           MAX(s.score)   AS high_score,
           MIN(s.score)   AS low_score,
           COUNT(s.score) AS num_scores
    FROM Assignment a
    LEFT JOIN Score s ON a.assignment_id = s.assignment_id
    WHERE a.assignment_id = ?
    """)

    # ── Task 5: List students in a course ────────────────────────────────────
    header("TASK 5 — All Students in CS101 (course_id=1)")
    students = q.students_in_course(conn, 1)
    print_table(students)
    print("""
  SQL:
    SELECT s.student_id, s.first_name, s.last_name, s.email
    FROM Student s
    JOIN Enrollment e ON s.student_id = e.student_id
    WHERE e.course_id = ?
    ORDER BY s.last_name, s.first_name
    """)

    # ── Task 6: Students with all scores ─────────────────────────────────────
    header("TASK 6 — Students in CS101 with All Scores")
    rows = q.students_with_scores(conn, 1)
    print_table(rows)
    print("""
  SQL:
    SELECT s.first_name, s.last_name,
           c.category_name, a.assignment_name, a.max_score, sc.score
    FROM Enrollment e
    JOIN Student    s  ON e.student_id    = s.student_id
    JOIN Category   c  ON c.course_id     = e.course_id
    JOIN Assignment a  ON a.category_id   = c.category_id
    LEFT JOIN Score sc ON sc.student_id   = s.student_id
                      AND sc.assignment_id = a.assignment_id
    WHERE e.course_id = ?
    ORDER BY s.last_name, s.first_name, c.category_name, a.assignment_name
    """)

    # ── Task 7: Add an assignment ─────────────────────────────────────────────
    header("TASK 7 — Add a New Assignment to CS101 (Homework: HW4, max=100)")
    new_id = q.add_assignment(conn, course_id=1, category_name="Homework",
                              assignment_name="HW4", max_score=100)
    print(f"\n  New assignment_id = {new_id}")
    rows = conn.execute(
        "SELECT * FROM Assignment WHERE category_id="
        "(SELECT category_id FROM Category WHERE course_id=1 AND category_name='Homework')"
    ).fetchall()
    print_table([dict(r) for r in rows], title="CS101 Homework assignments after insert")
    print("""
  SQL:
    INSERT INTO Assignment (category_id, assignment_name, max_score)
    VALUES (
        (SELECT category_id FROM Category WHERE course_id=? AND category_name=?),
        ?, ?
    )
    """)

    # ── Task 8: Change category weights ──────────────────────────────────────
    header("TASK 8 — Change CS101 Category Weights")
    print("\n  Before:")
    rows_before = conn.execute(
        "SELECT * FROM Category WHERE course_id=1"
    ).fetchall()
    print_table([dict(r) for r in rows_before])

    q.update_category_weights(conn, course_id=1, new_weights={
        "Participation": 5,
        "Homework":      25,
        "Tests":         50,
        "Projects":      20,
    })

    print("\n  After (Participation 10→5, Homework 20→25):")
    rows_after = conn.execute(
        "SELECT * FROM Category WHERE course_id=1"
    ).fetchall()
    print_table([dict(r) for r in rows_after])
    print("""
  SQL:
    UPDATE Category SET weight=? WHERE course_id=? AND category_name=?
    -- (run once per category in a single transaction)
    """)

    # ── Task 9: Add 2 points to all on Midterm ───────────────────────────────
    header("TASK 9 — Add 2 Points to ALL Students on CS101 Midterm (assignment_id=5)")
    print("\n  Scores BEFORE:")
    before = conn.execute(
        "SELECT s.first_name, s.last_name, sc.score "
        "FROM Score sc JOIN Student s ON sc.student_id=s.student_id "
        "WHERE sc.assignment_id=5 ORDER BY s.last_name"
    ).fetchall()
    print_table([dict(r) for r in before])

    updated = q.add_points_all(conn, assignment_id=5, points=2)
    print(f"\n  Rows updated: {updated}")

    print("\n  Scores AFTER (+2, capped at 100):")
    after = conn.execute(
        "SELECT s.first_name, s.last_name, sc.score "
        "FROM Score sc JOIN Student s ON sc.student_id=s.student_id "
        "WHERE sc.assignment_id=5 ORDER BY s.last_name"
    ).fetchall()
    print_table([dict(r) for r in after])
    print("""
  SQL:
    UPDATE Score
    SET score = MIN(score + 2,
                    (SELECT max_score FROM Assignment WHERE assignment_id = ?))
    WHERE assignment_id = ?
    """)

    # ── Task 10: Add 2 points only to Q-students on HW1 ─────────────────────
    header("TASK 10 — Add 2 Points to Q-Students on CS101 HW1 (assignment_id=2)")
    print("\n  Scores BEFORE:")
    before = conn.execute(
        "SELECT s.first_name, s.last_name, sc.score "
        "FROM Score sc JOIN Student s ON sc.student_id=s.student_id "
        "WHERE sc.assignment_id=2 ORDER BY s.last_name"
    ).fetchall()
    print_table([dict(r) for r in before])

    updated = q.add_points_q_students(conn, assignment_id=2, points=2)
    print(f"\n  Rows updated (Q-students only): {updated}")

    print("\n  Scores AFTER (only McQuillan and Quiroga get +2):")
    after = conn.execute(
        "SELECT s.first_name, s.last_name, sc.score "
        "FROM Score sc JOIN Student s ON sc.student_id=s.student_id "
        "WHERE sc.assignment_id=2 ORDER BY s.last_name"
    ).fetchall()
    print_table([dict(r) for r in after])
    print("""
  SQL:
    UPDATE Score
    SET score = MIN(score + 2,
                    (SELECT max_score FROM Assignment WHERE assignment_id = ?))
    WHERE assignment_id = ?
      AND student_id IN (
          SELECT student_id FROM Student
          WHERE last_name LIKE '%Q%' OR last_name LIKE '%q%'
      )
    """)

    # ── Task 11: Compute grade for a student ─────────────────────────────────
    header("TASK 11 — Compute Grade for Alice (student_id=1) in CS101 (course_id=1)")
    grade = q.compute_grade(conn, student_id=1, course_id=1)
    print(f"\n  Student: Alice Anderson")
    for cat in grade["breakdown"]:
        print(
            f"    {cat['category']:<15} weight={cat['weight']:5.1f}%  "
            f"earned={cat['earned']:6.1f}/{cat['possible']:.0f}  "
            f"contribution={cat['contribution']:.4f}%"
        )
    print(f"\n  *** Final Grade: {grade['final_grade']:.2f}% ***")
    print("""
  SQL (per category, joined):
    SELECT c.category_name, c.weight,
           SUM(COALESCE(sc.score, 0)) AS earned,
           SUM(a.max_score)           AS possible
    FROM Category c
    JOIN Assignment a  ON a.category_id   = c.category_id
    LEFT JOIN Score sc ON sc.assignment_id = a.assignment_id
                      AND sc.student_id   = ?
    WHERE c.course_id = ?
    GROUP BY c.category_id
    """)

    # Show all students' grades in CS101
    section("Grades for all students in CS101")
    enrollees = q.students_in_course(conn, 1)
    print(f"\n  {'Student':<25} {'Grade':>8}")
    print(f"  {'-'*25} {'-'*8}")
    for st in enrollees:
        g = q.compute_grade(conn, st["student_id"], 1)
        name = f"{st['first_name']} {st['last_name']}"
        print(f"  {name:<25} {g['final_grade']:>7.2f}%")

    # ── Task 12: Grade with drop-lowest ──────────────────────────────────────
    header("TASK 12 — Grade with Drop-Lowest for Alice in CS101")
    grade_dl = q.compute_grade_drop_lowest(conn, student_id=1, course_id=1)
    print(f"\n  Student: Alice Anderson  (drop lowest per category)")
    for cat in grade_dl["breakdown"]:
        dropped = (
            f"  [dropped assignment_id={cat['dropped_assignment_id']}]"
            if cat["dropped_assignment_id"]
            else "  [only 1 assignment, nothing dropped]"
        )
        print(
            f"    {cat['category']:<15} weight={cat['weight']:5.1f}%  "
            f"earned={cat['earned']:6.1f}/{cat['possible']:.0f}  "
            f"contribution={cat['contribution']:.4f}%{dropped}"
        )
    print(f"\n  *** Final Grade (drop-lowest): {grade_dl['final_grade']:.2f}% ***")
    print(f"  *** Normal grade:              {grade['final_grade']:.2f}% ***")

    # Show all students with drop-lowest
    section("Drop-Lowest Grades for all students in CS101")
    print(f"\n  {'Student':<25} {'Normal':>8}  {'Drop-Low':>9}")
    print(f"  {'-'*25} {'-'*8}  {'-'*9}")
    for st in enrollees:
        g_normal = q.compute_grade(conn, st["student_id"], 1)
        g_drop   = q.compute_grade_drop_lowest(conn, st["student_id"], 1)
        name = f"{st['first_name']} {st['last_name']}"
        print(
            f"  {name:<25} {g_normal['final_grade']:>7.2f}%  "
            f"{g_drop['final_grade']:>8.2f}%"
        )

    print(f"\n{'═'*70}")
    print("  Demo complete.")
    print(f"{'═'*70}\n")


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Grade Book Demo")
    parser.add_argument(
        "--db", default=":memory:",
        help="Path to SQLite database file (default: in-memory)"
    )
    parser.add_argument(
        "--reset", action="store_true",
        help="Delete existing database file and reload sample data"
    )
    args = parser.parse_args()

    if args.reset and args.db != ":memory:" and os.path.exists(args.db):
        os.remove(args.db)
        print(f"  Removed existing database: {args.db}")

    conn = database.get_connection(args.db)
    database.initialize_db(conn, load_sample_data=True)
    run_demo(conn)
    conn.close()


if __name__ == "__main__":
    main()
