"""Оқу процесі: сыныптар, оқушылар, бағалар, қатысу, кесте, үй тапсырмасы."""
from datetime import date, datetime, timedelta

from database.db import execute, query

WEEKDAYS = {1: "Дүйсенбі", 2: "Сейсенбі", 3: "Сәрсенбі", 4: "Бейсенбі", 5: "Жұма"}
LESSON_TIMES = {
    1: "08:30–09:15", 2: "09:25–10:10", 3: "10:25–11:10",
    4: "11:25–12:10", 5: "12:20–13:05", 6: "13:15–14:00",
}
STATUS_LABELS = {"present": "Қатысты", "absent": "Келмеді", "late": "Кешікті"}


# ---------- Анықтамалықтар ----------
def classes():
    return query("SELECT * FROM classes ORDER BY CAST(name AS INTEGER), name")


def subjects():
    return query("SELECT * FROM subjects ORDER BY id")


def teachers():
    return query("""SELECT t.*, s.name AS subject, s.color FROM teachers t
                    LEFT JOIN subjects s ON s.id = t.subject_id ORDER BY t.id""")


def teacher(teacher_id):
    return query("""SELECT t.*, s.name AS subject, s.color FROM teachers t
                    LEFT JOIN subjects s ON s.id = t.subject_id WHERE t.id = ?""", (teacher_id,), one=True)


def students(class_id=None):
    sql = """SELECT st.*, c.name AS class_name FROM students st
             JOIN classes c ON c.id = st.class_id"""
    if class_id:
        return query(sql + " WHERE st.class_id = ? ORDER BY st.full_name", (class_id,))
    return query(sql + " ORDER BY CAST(c.name AS INTEGER), c.name, st.full_name")


def student(student_id):
    return query("""SELECT st.*, c.name AS class_name FROM students st
                    JOIN classes c ON c.id = st.class_id WHERE st.id = ?""", (student_id,), one=True)


def counts():
    row = query("""SELECT
        (SELECT COUNT(*) FROM students) AS students,
        (SELECT COUNT(*) FROM teachers) AS teachers,
        (SELECT COUNT(*) FROM classes) AS classes,
        (SELECT COUNT(*) FROM clubs) AS clubs,
        (SELECT COUNT(*) FROM books) AS books,
        (SELECT ROUND(AVG(value), 2) FROM grades) AS avg_grade""", one=True)
    return dict(row)


# ---------- Бағалар ----------
def grades(class_id=None, subject_id=None, student_id=None, limit=200):
    sql = """SELECT g.*, st.full_name, c.name AS class_name, s.name AS subject, s.color
             FROM grades g JOIN students st ON st.id = g.student_id
             JOIN classes c ON c.id = st.class_id JOIN subjects s ON s.id = g.subject_id WHERE 1=1"""
    args = []
    if class_id:
        sql += " AND st.class_id = ?"
        args.append(class_id)
    if subject_id:
        sql += " AND g.subject_id = ?"
        args.append(subject_id)
    if student_id:
        sql += " AND g.student_id = ?"
        args.append(student_id)
    sql += " ORDER BY g.date DESC, g.id DESC LIMIT ?"
    args.append(limit)
    return query(sql, args)


def add_grade(student_id, subject_id, value, kind, comment=""):
    return execute("INSERT INTO grades(student_id, subject_id, value, kind, date, comment) VALUES (?, ?, ?, ?, ?, ?)",
                   (student_id, subject_id, value, kind, date.today().isoformat(), comment))


def subject_averages(student_id=None, class_id=None):
    sql = """SELECT s.id, s.name, s.color, s.icon, ROUND(AVG(g.value), 2) AS avg, COUNT(g.id) AS cnt
             FROM subjects s LEFT JOIN grades g ON g.subject_id = s.id
             LEFT JOIN students st ON st.id = g.student_id WHERE 1=1"""
    args = []
    if student_id:
        sql += " AND g.student_id = ?"
        args.append(student_id)
    if class_id:
        sql += " AND st.class_id = ?"
        args.append(class_id)
    sql += " GROUP BY s.id ORDER BY s.id"
    return query(sql, args)


def class_averages():
    return query("""SELECT c.id, c.name, ROUND(AVG(g.value), 2) AS avg FROM classes c
                    JOIN students st ON st.class_id = c.id JOIN grades g ON g.student_id = st.id
                    GROUP BY c.id ORDER BY CAST(c.name AS INTEGER), c.name""")


def grade_distribution():
    rows = query("SELECT value, COUNT(*) AS cnt FROM grades GROUP BY value")
    dist = {v: 0 for v in range(1, 11)}
    for r in rows:
        dist[r["value"]] = r["cnt"]
    return dist


def student_average(student_id):
    row = query("SELECT ROUND(AVG(value), 2) AS avg FROM grades WHERE student_id = ?", (student_id,), one=True)
    return row["avg"] or 0


def top_students(limit=5):
    return query("""SELECT st.id, st.full_name, st.avatar_color, c.name AS class_name, ROUND(AVG(g.value), 2) AS avg
                    FROM students st JOIN classes c ON c.id = st.class_id JOIN grades g ON g.student_id = st.id
                    GROUP BY st.id ORDER BY avg DESC LIMIT ?""", (limit,))


# ---------- Қатысу ----------
def attendance_rate(student_id=None, class_id=None, days=30):
    since = (date.today() - timedelta(days=days * 2)).isoformat()
    sql = """SELECT SUM(a.status = 'present') AS present, SUM(a.status = 'late') AS late,
                    SUM(a.status = 'absent') AS absent, COUNT(*) AS total
             FROM attendance a JOIN students st ON st.id = a.student_id WHERE a.date >= ?"""
    args = [since]
    if student_id:
        sql += " AND a.student_id = ?"
        args.append(student_id)
    if class_id:
        sql += " AND st.class_id = ?"
        args.append(class_id)
    r = dict(query(sql, args, one=True))
    total = r["total"] or 0
    r = {k: (v or 0) for k, v in r.items()}
    r["rate"] = round((r["present"] + r["late"]) * 100 / total, 1) if total else 0
    return r


def attendance_trend(class_id=None, days=30):
    sql = """SELECT a.date, ROUND(100.0 * SUM(a.status != 'absent') / COUNT(*), 1) AS rate,
                    SUM(a.status = 'absent') AS absent, SUM(a.status = 'late') AS late
             FROM attendance a JOIN students st ON st.id = a.student_id"""
    args = []
    if class_id:
        sql += " WHERE st.class_id = ?"
        args.append(class_id)
    sql += " GROUP BY a.date ORDER BY a.date DESC LIMIT ?"
    args.append(days)
    return list(reversed(query(sql, args)))


def attendance_by_class():
    return query("""SELECT c.name, ROUND(100.0 * SUM(a.status != 'absent') / COUNT(*), 1) AS rate,
                           SUM(a.status = 'absent') AS absent, SUM(a.status = 'late') AS late
                    FROM attendance a JOIN students st ON st.id = a.student_id
                    JOIN classes c ON c.id = st.class_id GROUP BY c.id ORDER BY CAST(c.name AS INTEGER), c.name""")


def attendance_for_student(student_id, limit=15):
    return query("SELECT * FROM attendance WHERE student_id = ? ORDER BY date DESC LIMIT ?", (student_id, limit))


def attendance_for_class_on(class_id, day):
    rows = query("""SELECT st.id, st.full_name, st.avatar_color, a.status FROM students st
                    LEFT JOIN attendance a ON a.student_id = st.id AND a.date = ?
                    WHERE st.class_id = ? ORDER BY st.full_name""", (day, class_id))
    return rows


def save_attendance(day, statuses):
    for sid, status in statuses.items():
        if status not in STATUS_LABELS:
            continue
        execute("""INSERT INTO attendance(student_id, date, status) VALUES (?, ?, ?)
                   ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status""", (sid, day, status))


def absentee_ranking(limit=8):
    return query("""SELECT st.full_name, c.name AS class_name, SUM(a.status = 'absent') AS absent,
                           SUM(a.status = 'late') AS late
                    FROM attendance a JOIN students st ON st.id = a.student_id JOIN classes c ON c.id = st.class_id
                    GROUP BY st.id ORDER BY absent DESC, late DESC LIMIT ?""", (limit,))


# ---------- Кесте ----------
def schedule_for_class(class_id):
    rows = query("""SELECT sc.*, s.name AS subject, s.color, s.icon, t.full_name AS teacher
                    FROM schedule sc JOIN subjects s ON s.id = sc.subject_id
                    LEFT JOIN teachers t ON t.id = sc.teacher_id
                    WHERE sc.class_id = ? ORDER BY sc.weekday, sc.lesson_no""", (class_id,))
    grid = {wd: [] for wd in WEEKDAYS}
    for r in rows:
        grid[r["weekday"]].append(r)
    return grid


def schedule_today(class_id):
    """Бүгінгі сабақтар. Демалыс күні болса — келесі оқу күнінің (дүйсенбі) кестесі."""
    wd = date.today().isoweekday()
    if wd > 5:
        wd = 1
    return wd, query("""SELECT sc.*, s.name AS subject, s.color, s.icon, t.full_name AS teacher
                        FROM schedule sc JOIN subjects s ON s.id = sc.subject_id
                        LEFT JOIN teachers t ON t.id = sc.teacher_id
                        WHERE sc.class_id = ? AND sc.weekday = ? ORDER BY sc.lesson_no""", (class_id, wd))


def schedule_for_teacher(teacher_id):
    return query("""SELECT sc.*, c.name AS class_name, s.name AS subject, s.color FROM schedule sc
                    JOIN classes c ON c.id = sc.class_id JOIN subjects s ON s.id = sc.subject_id
                    WHERE sc.teacher_id = ? ORDER BY sc.weekday, sc.lesson_no""", (teacher_id,))


# ---------- Үй тапсырмасы ----------
def homework_list(class_id=None, student_id=None):
    sql = """SELECT h.*, s.name AS subject, s.color, s.icon, c.name AS class_name,
                    (SELECT COUNT(*) FROM homework_done d WHERE d.homework_id = h.id) AS done_count,
                    (SELECT COUNT(*) FROM students st WHERE st.class_id = h.class_id) AS class_size"""
    args = []
    if student_id:
        sql += ", EXISTS(SELECT 1 FROM homework_done d WHERE d.homework_id = h.id AND d.student_id = ?) AS done"
        args.append(student_id)
    else:
        sql += ", 0 AS done"
    sql += """ FROM homework h JOIN subjects s ON s.id = h.subject_id JOIN classes c ON c.id = h.class_id
               WHERE 1=1"""
    if class_id:
        sql += " AND h.class_id = ?"
        args.append(class_id)
    sql += " ORDER BY h.due_date ASC"
    return query(sql, args)


def add_homework(class_id, subject_id, title, description, due_date):
    return execute("""INSERT INTO homework(class_id, subject_id, title, description, due_date, created_at)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (class_id, subject_id, title, description, due_date, date.today().isoformat()))


def toggle_homework(homework_id, student_id):
    exists = query("SELECT 1 FROM homework_done WHERE homework_id = ? AND student_id = ?",
                   (homework_id, student_id), one=True)
    if exists:
        execute("DELETE FROM homework_done WHERE homework_id = ? AND student_id = ?", (homework_id, student_id))
        return False
    execute("INSERT INTO homework_done(homework_id, student_id, done_at) VALUES (?, ?, ?)",
            (homework_id, student_id, datetime.now().isoformat(timespec="minutes")))
    return True


def delete_homework(homework_id):
    execute("DELETE FROM homework WHERE id = ?", (homework_id,))


def homework_completion_by_subject():
    return query("""SELECT s.name, s.color,
                           ROUND(100.0 * SUM((SELECT COUNT(*) FROM homework_done d WHERE d.homework_id = h.id))
                                 / SUM((SELECT COUNT(*) FROM students st WHERE st.class_id = h.class_id)), 1) AS rate
                    FROM homework h JOIN subjects s ON s.id = h.subject_id GROUP BY s.id ORDER BY s.id""")
