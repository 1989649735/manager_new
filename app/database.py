import sqlite3
import threading

class Database:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, "_connection"):
            return
        self._connection = None

    def _get_path(self):
        from app.config import Config
        return Config.get_db_path()

    @property
    def connection(self):
        if self._connection is None:
            self._connection = sqlite3.connect(self._get_path(), check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA journal_mode=WAL")
            self._connection.execute("PRAGMA foreign_keys=ON")
        return self._connection

    def init_tables(self):
        conn = self.connection
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS violation_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                points INTEGER NOT NULL CHECK(points >= 1),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS note_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                violation_type_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                violation_type_id INTEGER NOT NULL,
                category_id INTEGER,
                content TEXT NOT NULL,
                FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES note_categories(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                violation_type_id INTEGER NOT NULL,
                points INTEGER NOT NULL,
                note TEXT DEFAULT '',
                record_date DATE NOT NULL,
                group_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS record_groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                student_name TEXT NOT NULL,
                violation_type_id INTEGER NOT NULL,
                violation_name TEXT NOT NULL,
                total_points INTEGER NOT NULL,
                note TEXT DEFAULT '',
                record_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (violation_type_id) REFERENCES violation_types(id) ON DELETE RESTRICT
            );

            CREATE INDEX IF NOT EXISTS idx_records_student ON records(student_id);
            CREATE INDEX IF NOT EXISTS idx_records_violation ON records(violation_type_id);
            CREATE INDEX IF NOT EXISTS idx_records_date ON records(record_date);
            CREATE INDEX IF NOT EXISTS idx_notes_violation ON notes(violation_type_id);
            CREATE INDEX IF NOT EXISTS idx_note_categories_violation ON note_categories(violation_type_id);
        """)
        conn.commit()

        self._migrate_add_group_id()

    def _migrate_add_group_id(self):
        conn = self.connection
        cur = conn.execute("PRAGMA table_info(records)")
        columns = [row[1] for row in cur.fetchall()]
        if "group_id" not in columns:
            conn.execute("ALTER TABLE records ADD COLUMN group_id INTEGER")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_records_group ON records(group_id)")
            conn.commit()

    def close(self):
        if self._connection:
            self._connection.close()
            self._connection = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
