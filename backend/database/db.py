import sqlite3
import os

DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "civicsolve.db"
)


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def add_column_if_missing(connection, table, column, data_type):
    columns = [
        row["name"]
        for row in connection.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    ]

    if column not in columns:
        connection.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {data_type}"
        )


def init_db():
    connection = get_db_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'Submitted',
                solutions TEXT,
                category TEXT,
                district TEXT,
                village TEXT,
                location TEXT,
                image_path TEXT
            )
        """)

        add_column_if_missing(
            connection, "users", "department", "TEXT"
        )

        add_column_if_missing(
            connection, "users", "api_token", "TEXT"
        )

        add_column_if_missing(
            connection, "problems", "department", "TEXT"
        )

        # Community comments
        connection.execute("""
            CREATE TABLE IF NOT EXISTS problem_comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                comment TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (problem_id) REFERENCES problems(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Support votes
        connection.execute("""
            CREATE TABLE IF NOT EXISTS problem_support (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(problem_id, user_id),
                FOREIGN KEY (problem_id) REFERENCES problems(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Community-shared solutions
        connection.execute("""
            CREATE TABLE IF NOT EXISTS community_solutions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                solution TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (problem_id) REFERENCES problems(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        connection.commit()
        print("Database initialized successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    init_db()