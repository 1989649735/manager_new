from app.database import Database


class ViolationTypeDAO:
    @staticmethod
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
    def add(name, points):
        db = Database.get_instance()
        cur = db.connection.execute(
            "INSERT INTO violation_types (name, points) VALUES (?, ?)",
            (name, points),
        )
        db.connection.commit()
        return cur.lastrowid

    @staticmethod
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
