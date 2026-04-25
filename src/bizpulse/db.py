"""SQLite database layer for bizpulse."""

import sqlite3
import os
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple

from .models import Transaction, Project, TransactionType

DB_FILENAME = "bizpulse.db"


def get_db_path() -> str:
    base = os.environ.get("BIZPULSE_HOME", os.path.join(os.path.expanduser("~"), ".bizpulse"))
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, DB_FILENAME)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            rate INTEGER,
            status TEXT NOT NULL DEFAULT 'active',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK(type IN ('revenue', 'expense')),
            amount INTEGER NOT NULL CHECK(amount >= 0),
            category TEXT NOT NULL DEFAULT '',
            project TEXT NOT NULL DEFAULT '',
            note TEXT NOT NULL DEFAULT '',
            date TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
        CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(type);
        CREATE INDEX IF NOT EXISTS idx_transactions_project ON transactions(project);
    """)
    conn.commit()
    conn.close()


def add_transaction(txn: Transaction) -> int:
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO transactions (type, amount, category, project, note, date, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (txn.type.value, txn.amount, txn.category, txn.project, txn.note,
         txn.date, txn.created_at),
    )
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def add_project(project: Project) -> int:
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO projects (name, rate, status, created_at) VALUES (?, ?, ?, ?)",
        (project.name, project.rate, project.status, project.created_at),
    )
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_transactions(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    txn_type: Optional[TransactionType] = None,
    project: Optional[str] = None,
    category: Optional[str] = None,
) -> List[Transaction]:
    conn = get_connection()
    query = "SELECT * FROM transactions WHERE 1=1"
    params: list = []

    if start_date:
        query += " AND date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND date <= ?"
        params.append(end_date)
    if txn_type:
        query += " AND type = ?"
        params.append(txn_type.value)
    if project:
        query += " AND project = ?"
        params.append(project)
    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY date DESC, id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()

    return [_row_to_transaction(r) for r in rows]


def get_projects(status: Optional[str] = "active") -> List[Project]:
    conn = get_connection()
    query = "SELECT * FROM projects WHERE 1=1"
    params: list = []
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY name"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [_row_to_project(r) for r in rows]


def get_revenue_total(start_date: str, end_date: str) -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions "
        "WHERE type = 'revenue' AND date >= ? AND date <= ?",
        (start_date, end_date),
    ).fetchone()
    conn.close()
    return row[0] if row else 0


def get_expense_total(start_date: str, end_date: str) -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions "
        "WHERE type = 'expense' AND date >= ? AND date <= ?",
        (start_date, end_date),
    ).fetchone()
    conn.close()
    return row[0] if row else 0


def get_monthly_breakdown(months: int = 12) -> List[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT strftime('%Y-%m', date) AS month, type, SUM(amount) AS total "
        "FROM transactions "
        "WHERE date >= date('now', ?) "
        "GROUP BY month, type ORDER BY month",
        (f"-{months} months",),
    ).fetchall()
    conn.close()

    breakdown: dict = {}
    for r in rows:
        m = r["month"]
        if m not in breakdown:
            breakdown[m] = {"month": m, "revenue": 0, "expense": 0}
        breakdown[m][r["type"]] = r["total"]
    return list(breakdown.values())


def get_project_revenue(start_date: str, end_date: str) -> List[tuple]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT project, SUM(amount) AS total FROM transactions "
        "WHERE type = 'revenue' AND date >= ? AND date <= ? AND project != '' "
        "GROUP BY project ORDER BY total DESC",
        (start_date, end_date),
    ).fetchall()
    conn.close()
    return [(r["project"], r["total"]) for r in rows]


def get_project_expenses(start_date: str, end_date: str) -> List[tuple]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT project, SUM(amount) AS total FROM transactions "
        "WHERE type = 'expense' AND date >= ? AND date <= ? AND project != '' "
        "GROUP BY project ORDER BY total DESC",
        (start_date, end_date),
    ).fetchall()
    conn.close()
    return [(r["project"], r["total"]) for r in rows]


def get_category_breakdown(start_date: str, end_date: str) -> List[tuple]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT category, SUM(amount) AS total FROM transactions "
        "WHERE type = 'expense' AND date >= ? AND date <= ? AND category != '' "
        "GROUP BY category ORDER BY total DESC",
        (start_date, end_date),
    ).fetchall()
    conn.close()
    return [(r["category"], r["total"]) for r in rows]


def delete_transaction(txn_id: int) -> bool:
    conn = get_connection()
    conn.execute("DELETE FROM transactions WHERE id = ?", (txn_id,))
    conn.commit()
    deleted = conn.total_changes > 0
    conn.close()
    return deleted


def get_cash_balance() -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(CASE WHEN type='revenue' THEN amount ELSE -amount END), 0) "
        "FROM transactions"
    ).fetchone()
    conn.close()
    return row[0] if row else 0


def _row_to_transaction(row: sqlite3.Row) -> Transaction:
    return Transaction(
        id=row["id"],
        type=TransactionType(row["type"]),
        amount=row["amount"],
        category=row["category"],
        project=row["project"],
        note=row["note"],
        date=row["date"],
        created_at=row["created_at"],
    )


def _row_to_project(row: sqlite3.Row) -> Project:
    return Project(
        id=row["id"],
        name=row["name"],
        rate=row["rate"],
        status=row["status"],
        created_at=row["created_at"],
    )
