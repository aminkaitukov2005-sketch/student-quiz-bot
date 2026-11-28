
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent / "student_quiz.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


# Автоматическое создание таблиц
def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                registered_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_answer INTEGER NOT NULL,
                FOREIGN KEY (subject_id) REFERENCES subjects(id)
            );

            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
                CHECK (total > 0 AND score BETWEEN 0 AND total),
                FOREIGN KEY (user_id) REFERENCES users(telegram_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(id)
            );
        """)

    print("База данных успешно инициализирована.")
    print("Таблицы users, subjects, questions, results готовы.")


# Регистрация пользователя
def add_user(telegram_id, full_name):
    with get_connection() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO users
            (telegram_id, full_name)
            VALUES (?, ?)
        """, (telegram_id, full_name))


# Добавление учебного предмета
def add_subject(name):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO subjects (name) VALUES (?)",
            (name,)
        )
        return conn.execute(
            "SELECT id FROM subjects WHERE name = ?",
            (name,)
        ).fetchone()[0]


# Сохранение результата тестирования
def save_result(user_id, subject_id, score, total):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO results
            (user_id, subject_id, score, total)
            VALUES (?, ?, ?, ?)
        """, (user_id, subject_id, score, total))


# Чтение результатов тестирования
def get_results(user_id):
    with get_connection() as conn:
        return conn.execute("""
            SELECT users.full_name, subjects.name,
                   results.score, results.total,
                   results.completed_at
            FROM results
            JOIN users ON users.telegram_id = results.user_id
            JOIN subjects ON subjects.id = results.subject_id
            WHERE results.user_id = ?
            ORDER BY results.id DESC
        """, (user_id,)).fetchall()


# Проверка работоспособности базы данных
if __name__ == "__main__":
    init_db()

    test_user_id = -1
    add_user(test_user_id, "Тестовый студент")
    subject_id = add_subject("Информатика")

    if not get_results(test_user_id):
        save_result(test_user_id, subject_id, 8, 10)
        print("Тестовая запись успешно добавлена.")
    else:
        print("Ранее сохранённая запись найдена.")

    print("\nРезультаты чтения из базы данных:")

    for name, subject, score, total, date in get_results(test_user_id):
        print(f"Пользователь: {name}")
        print(f"Предмет: {subject}")
        print(f"Результат: {score}/{total}")
        print(f"Процент: {score / total * 100:.0f}%")
        print(f"Дата: {date}")

    print("\nПроверка базы данных завершена успешно!")
