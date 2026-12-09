import json
import sqlite3
import tempfile
from pathlib import Path


def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS accounts (
            id TEXT PRIMARY KEY,
            org_id TEXT NOT NULL,
            balance_cents INTEGER NOT NULL CHECK (balance_cents >= 0)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ledger_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_id TEXT NOT NULL,
            to_id TEXT NOT NULL,
            amount_cents INTEGER NOT NULL
        )
        """
    )
    return conn


def transfer_funds(
    conn: sqlite3.Connection,
    from_id: str,
    to_id: str,
    amount_cents: int,
    fail_after_debit: bool = False,
) -> None:
    if amount_cents <= 0:
        raise ValueError("amount_cents must be positive")
    conn.execute("BEGIN")
    try:
        row = conn.execute("SELECT balance_cents FROM accounts WHERE id = ?", (from_id,)).fetchone()
        if not row or row["balance_cents"] < amount_cents:
            raise ValueError("insufficient funds")
        conn.execute("UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?", (amount_cents, from_id))
        if fail_after_debit:
            raise RuntimeError("simulated credit failure")
        conn.execute("UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?", (amount_cents, to_id))
        conn.execute(
            "INSERT INTO ledger_entries (from_id, to_id, amount_cents) VALUES (?, ?, ?)",
            (from_id, to_id, amount_cents),
        )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def export_org_accounts(
    conn: sqlite3.Connection,
    org_id: str,
    temp_dir: Path,
    fail_mid_export: bool = False,
) -> str:
    rows = [
        dict(r)
        for r in conn.execute("SELECT id, org_id, balance_cents FROM accounts WHERE org_id = ?", (org_id,)).fetchall()
    ]
    fd, tmp_name = tempfile.mkstemp(prefix="export_", suffix=".json", dir=str(temp_dir))
    tmp_path = Path(tmp_name)
    try:
        with open(fd, "w", encoding="utf-8") as handle:
            if fail_mid_export:
                raise RuntimeError("simulated export failure")
            json.dump(rows, handle)
        return tmp_path.read_text(encoding="utf-8")
    finally:
        tmp_path.unlink(missing_ok=True)
