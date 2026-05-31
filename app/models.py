import logging
import functools

_logger = logging.getLogger(__name__)


def safe_db(name=None):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            op_name = name or func.__name__
            try:
                return func(*args, **kwargs)
            except Exception as e:
                _logger.error(f"DB operation '{op_name}' failed: {e}", exc_info=True)
                raise RuntimeError(f"数据库操作失败({op_name}): {e}") from e
        return wrapper
    return decorator

from app.database import Database


class ViolationTypeDAO:
    @staticmethod
    @safe_db()
    def get_all():
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, name, points, created_at FROM violation_types ORDER BY id"
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_by_id(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, name, points FROM violation_types WHERE id = ?", (vt_id,)
        )
        row = cur.fetchone()
        return dict(row) if row else None

    @staticmethod
    @safe_db()
    def add(name, points):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO violation_types (name, points) VALUES (?, ?)",
            (name, points),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    @safe_db()
    def batch_add(items):
        db = Database.get_instance()
        cur = db.connection.executemany(
            "INSERT OR IGNORE INTO violation_types (name, points) VALUES (?, ?)",
            items,
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def update_points(vt_id, points):
        db = Database.get_instance()
        cur = db.connection.execute(
            "UPDATE violation_types SET points = ? WHERE id = ?", (points, vt_id)
        )
        db.connection.commit()
        return cur.rowcount > 0

    @staticmethod
    def batch_update_points(ids, points):
        db = Database.get_instance()
        placeholders = ",".join("?" * len(ids))
        cur = db.connection.execute(
            f"UPDATE violation_types SET points = ? WHERE id IN ({placeholders})",
            [points] + list(ids),
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def delete(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "DELETE FROM violation_types WHERE id = ?", (vt_id,)
        )
        db.connection.commit()
        return cur.rowcount > 0

    @staticmethod
    def batch_delete(ids):
        db = Database.get_instance()
        placeholders = ",".join("?" * len(ids))
        cur = db.connection.execute(
            f"DELETE FROM violation_types WHERE id IN ({placeholders})", list(ids)
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def has_records(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT COUNT(*) FROM records WHERE violation_type_id = ?", (vt_id,)
        )
        return cur.fetchone()[0] > 0

    @staticmethod
    def any_has_records(ids):
        db = Database.get_instance()
        placeholders = ",".join("?" * len(ids))
        cur = db.connection.execute(
            f"SELECT COUNT(*) FROM records WHERE violation_type_id IN ({placeholders})",
            list(ids),
        )
        return cur.fetchone()[0] > 0


class NoteCategoryDAO:
    @staticmethod
    def get_by_violation_type(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, name FROM note_categories WHERE violation_type_id = ? ORDER BY id",
            (vt_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_with_counts(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            """SELECT nc.id, nc.name,
                      (SELECT COUNT(*) FROM notes n WHERE n.category_id = nc.id) as count
               FROM note_categories nc
               WHERE nc.violation_type_id = ?
               ORDER BY nc.id""",
            (vt_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def add(vt_id, name):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO note_categories (violation_type_id, name) VALUES (?, ?)",
            (vt_id, name),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    def delete(cat_id):
        db = Database.get_instance()
        db.connection.execute("DELETE FROM note_categories WHERE id = ?", (cat_id,))
        db.connection.commit()
        return True


class NoteDAO:
    @staticmethod
    def get_by_violation_type(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            """SELECT n.id, n.content, n.category_id,
                      COALESCE(nc.name, '无分类') as category_name
               FROM notes n
               LEFT JOIN note_categories nc ON n.category_id = nc.id
               WHERE n.violation_type_id = ?
               ORDER BY nc.id, n.id""",
            (vt_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_by_category(cat_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, content, category_id FROM notes WHERE category_id = ? ORDER BY id",
            (cat_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_no_category(vt_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, content FROM notes WHERE violation_type_id = ? AND category_id IS NULL ORDER BY id",
            (vt_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def add(vt_id, cat_id, content):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO notes (violation_type_id, category_id, content) VALUES (?, ?, ?)",
            (vt_id, cat_id, content),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    def batch_add(vt_id, cat_id, contents):
        db = Database.get_instance()
        records = [(vt_id, cat_id, c) for c in contents]
        cur = db.connection.executemany(
            "INSERT INTO notes (violation_type_id, category_id, content) VALUES (?, ?, ?)",
            records,
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def delete(note_id):
        db = Database.get_instance()
        db.connection.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        db.connection.commit()
        return True

    @staticmethod
    def update(note_id, content):
        db = Database.get_instance()
        db.connection.execute(
            "UPDATE notes SET content = ? WHERE id = ?", (content, note_id)
        )
        db.connection.commit()
        return True

    @staticmethod
    def update_category(note_id, cat_id):
        db = Database.get_instance()
        db.connection.execute(
            "UPDATE notes SET category_id = ? WHERE id = ?", (cat_id, note_id)
        )
        db.connection.commit()
        return True

    @staticmethod
    def search(vt_id, keyword):
        db = Database.get_instance()
        cur = db.connection.execute(
            """SELECT n.id, n.content, n.category_id,
                      COALESCE(nc.name, '无分类') as category_name
               FROM notes n
               LEFT JOIN note_categories nc ON n.category_id = nc.id
               WHERE n.violation_type_id = ? AND n.content LIKE ?
               ORDER BY nc.id, n.id""",
            (vt_id, f"%{keyword}%"),
        )
        return [dict(row) for row in cur.fetchall()]


class RecordGroupDAO:
    @staticmethod
    def create(student_id, student_name, vt_id, vt_name, total_points, note, record_date):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO record_groups (student_id, student_name, violation_type_id, violation_name, total_points, note, record_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (student_id, student_name, vt_id, vt_name, total_points, note, record_date),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    def get_by_id(group_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            """SELECT rg.id as group_id, rg.student_id, rg.student_name,
                      rg.violation_type_id, rg.violation_name,
                      rg.total_points, rg.note, rg.record_date, rg.created_at,
                      (SELECT COUNT(*) FROM records r WHERE r.group_id = rg.id) as member_count
               FROM record_groups rg WHERE rg.id = ?""",
            (group_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_members(group_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, student_id, violation_type_id, points, note, record_date, created_at FROM records WHERE group_id = ? ORDER BY id",
            (group_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def delete_group(group_id):
        db = Database.get_instance()
        db.connection.execute("DELETE FROM records WHERE group_id = ?", (group_id,))
        db.connection.execute("DELETE FROM record_groups WHERE id = ?", (group_id,))
        db.connection.commit()
        return True

    @staticmethod
    def remove_record_from_group(record_id):
        db = Database.get_instance()
        cur = db.connection.execute("SELECT group_id FROM records WHERE id = ?", (record_id,))
        row = cur.fetchone()
        if not row or not row[0]:
            return True
        gid = row[0]
        db.connection.execute("UPDATE records SET group_id = NULL WHERE id = ?", (record_id,))
        cur = db.connection.execute(
            "SELECT COALESCE(SUM(points), 0), COUNT(*) FROM records WHERE group_id = ?", (gid,)
        )
        new_total, remaining = cur.fetchone()
        if remaining > 0:
            db.connection.execute(
                "UPDATE record_groups SET total_points = ? WHERE id = ?", (new_total, gid)
            )
        db.connection.commit()
        return True

    @staticmethod
    def query_group_summaries(student_id=None, violation_type_id=None, start_date=None, end_date=None, note_keyword=None):
        db = Database.get_instance()
        conditions = []
        params = []

        if student_id:
            conditions.append("rg.student_id = ?")
            params.append(student_id)
        if violation_type_id:
            conditions.append("rg.violation_type_id = ?")
            params.append(violation_type_id)
        if start_date:
            conditions.append("rg.record_date >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("rg.record_date <= ?")
            params.append(end_date)
        if note_keyword:
            conditions.append("rg.note LIKE ?")
            params.append(f"%{note_keyword}%")

        where = " AND ".join(conditions) if conditions else "1=1"
        sql = f"""
            SELECT rg.id as group_id, rg.student_id, rg.student_name,
                   rg.violation_type_id, rg.violation_name,
                   rg.total_points, rg.note, rg.record_date, rg.created_at,
                   (SELECT COUNT(*) FROM records r WHERE r.group_id = rg.id) as member_count
            FROM record_groups rg
            WHERE {where}
            ORDER BY rg.record_date DESC, rg.id DESC
        """
        cur = db.connection.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]


class StudentDAO:
    @staticmethod
    def get_all():
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, name, created_at FROM students ORDER BY id"
        )
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_by_id(student_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "SELECT id, name FROM students WHERE id = ?", (student_id,)
        )
        row = cur.fetchone()
        return dict(row) if row else None

    @staticmethod
    def add(name):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO students (name) VALUES (?)", (name,)
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    def batch_add(names):
        db = Database.get_instance()
        records = [(name,) for name in names if name.strip()]
        cur = db.connection.executemany(
            "INSERT INTO students (name) VALUES (?)", records
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def delete(student_id):
        db = Database.get_instance()
        cur = db.connection.execute(
            "DELETE FROM students WHERE id = ?", (student_id,)
        )
        db.connection.commit()
        return cur.rowcount > 0

    @staticmethod
    def batch_delete(ids):
        db = Database.get_instance()
        placeholders = ",".join("?" * len(ids))
        cur = db.connection.execute(
            f"DELETE FROM students WHERE id IN ({placeholders})", list(ids)
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def get_total_points(student_id, start_date=None, end_date=None):
        db = Database.get_instance()
        if start_date and end_date:
            cur = db.connection.execute(
                "SELECT COALESCE(SUM(points), 0) FROM records WHERE student_id = ? AND record_date BETWEEN ? AND ?",
                (student_id, start_date, end_date),
            )
        else:
            cur = db.connection.execute(
                "SELECT COALESCE(SUM(points), 0) FROM records WHERE student_id = ?",
                (student_id,),
            )
        return cur.fetchone()[0]


class RecordDAO:
    @staticmethod
    def get_all():
        db = Database.get_instance()
        cur = db.connection.execute("""
            SELECT r.id, r.student_id, s.name as student_name,
                   r.violation_type_id, v.name as violation_name,
                   r.points, r.note, r.record_date, r.created_at, r.group_id
            FROM records r
            JOIN students s ON r.student_id = s.id
            JOIN violation_types v ON r.violation_type_id = v.id
            ORDER BY r.id DESC
        """)
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_by_id(record_id):
        db = Database.get_instance()
        cur = db.connection.execute("""
            SELECT r.id, r.student_id, s.name as student_name,
                   r.violation_type_id, v.name as violation_name,
                   r.points, r.note, r.record_date, r.created_at, r.group_id
            FROM records r
            JOIN students s ON r.student_id = s.id
            JOIN violation_types v ON r.violation_type_id = v.id
            WHERE r.id = ?
        """, (record_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_group_id(record_id):
        db = Database.get_instance()
        cur = db.connection.execute("SELECT group_id FROM records WHERE id = ?", (record_id,))
        row = cur.fetchone()
        return row[0] if row else None

    @staticmethod
    def add(student_id, vt_id, points, note, record_date, group_id=None):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO records (student_id, violation_type_id, points, note, record_date, group_id) VALUES (?, ?, ?, ?, ?, ?)",
            (student_id, vt_id, points, note, record_date, group_id),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
    @safe_db()
    def batch_add(records, group_id=None):
        db = Database.get_instance()
        data = [(*r, group_id) for r in records]
        cur = db.connection.executemany(
            "INSERT INTO records (student_id, violation_type_id, points, note, record_date, group_id) VALUES (?, ?, ?, ?, ?, ?)",
            data,
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def delete(record_id):
        db = Database.get_instance()
        cur = db.connection.execute("DELETE FROM records WHERE id = ?", (record_id,))
        db.connection.commit()
        return cur.rowcount > 0

    @staticmethod
    def batch_delete(ids):
        db = Database.get_instance()
        placeholders = ",".join("?" * len(ids))
        cur = db.connection.execute(
            f"DELETE FROM records WHERE id IN ({placeholders})", list(ids)
        )
        db.connection.commit()
        return cur.rowcount

    @staticmethod
    def query(student_id=None, violation_type_id=None, start_date=None, end_date=None, note_keyword=None):
        db = Database.get_instance()
        conditions = ["r.group_id IS NULL"]
        params = []

        if student_id:
            conditions.append("r.student_id = ?")
            params.append(student_id)
        if violation_type_id:
            conditions.append("r.violation_type_id = ?")
            params.append(violation_type_id)
        if start_date:
            conditions.append("r.record_date >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("r.record_date <= ?")
            params.append(end_date)
        if note_keyword:
            conditions.append("r.note LIKE ?")
            params.append(f"%{note_keyword}%")

        where = " AND ".join(conditions)
        sql = f"""
            SELECT r.id, r.student_id, s.name as student_name,
                   r.violation_type_id, v.name as violation_name,
                   r.points, r.note, r.record_date, r.created_at
            FROM records r
            JOIN students s ON r.student_id = s.id
            JOIN violation_types v ON r.violation_type_id = v.id
            WHERE {where}
            ORDER BY r.record_date DESC, r.id DESC
        """
        cur = db.connection.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_ranking(start_date=None, end_date=None):
        db = Database.get_instance()
        if start_date and end_date:
            cur = db.connection.execute("""
                SELECT s.id, s.name, COALESCE(SUM(r.points), 0) as total_points
                FROM students s
                LEFT JOIN records r ON s.id = r.student_id AND r.record_date BETWEEN ? AND ?
                GROUP BY s.id, s.name
                ORDER BY total_points DESC
            """, (start_date, end_date))
        else:
            cur = db.connection.execute("""
                SELECT s.id, s.name, COALESCE(SUM(r.points), 0) as total_points
                FROM students s
                LEFT JOIN records r ON s.id = r.student_id
                GROUP BY s.id, s.name
                ORDER BY total_points DESC
            """)
        return [dict(row) for row in cur.fetchall()]

    @staticmethod
    def get_statistics(start_date=None, end_date=None):
        db = Database.get_instance()

        if start_date and end_date:
            total_count = db.connection.execute(
                "SELECT COUNT(*) FROM records WHERE record_date BETWEEN ? AND ?",
                (start_date, end_date)
            ).fetchone()[0]
            total_points = db.connection.execute(
                "SELECT COALESCE(SUM(points), 0) FROM records WHERE record_date BETWEEN ? AND ?",
                (start_date, end_date)
            ).fetchone()[0]
            top_student = db.connection.execute("""
                SELECT s.name, COALESCE(SUM(r.points), 0) as pts
                FROM records r JOIN students s ON r.student_id = s.id
                WHERE r.record_date BETWEEN ? AND ?
                GROUP BY s.id ORDER BY pts DESC LIMIT 1
            """, (start_date, end_date)).fetchone()
            top_violation = db.connection.execute("""
                SELECT v.name, COUNT(*) as cnt
                FROM records r JOIN violation_types v ON r.violation_type_id = v.id
                WHERE r.record_date BETWEEN ? AND ?
                GROUP BY v.id ORDER BY cnt DESC LIMIT 1
            """, (start_date, end_date)).fetchone()
        else:
            total_count = db.connection.execute("SELECT COUNT(*) FROM records").fetchone()[0]
            total_points = db.connection.execute("SELECT COALESCE(SUM(points), 0) FROM records").fetchone()[0]
            top_student = db.connection.execute("""
                SELECT s.name, COALESCE(SUM(r.points), 0) as pts
                FROM records r JOIN students s ON r.student_id = s.id
                GROUP BY s.id ORDER BY pts DESC LIMIT 1
            """).fetchone()
            top_violation = db.connection.execute("""
                SELECT v.name, COUNT(*) as cnt
                FROM records r JOIN violation_types v ON r.violation_type_id = v.id
                GROUP BY v.id ORDER BY cnt DESC LIMIT 1
            """).fetchone()

        return {
            "total_count": total_count,
            "total_points": total_points,
            "top_student": top_student["name"] if top_student else "无",
            "top_student_pts": top_student["pts"] if top_student else 0,
            "top_violation": top_violation["name"] if top_violation else "无",
            "top_violation_cnt": top_violation["cnt"] if top_violation else 0,
        }
