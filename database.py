"""
database.py
---------------
This module provides simple persistent storage for tracking the outcomes
of slot machine spins. It uses SQLite via Python's built-in `sqlite3`
module to create a database file, record the results of spins, and
retrieve aggregate statistics.

Functions:
    init_db(db_path: str) -> None
        Create the SQLite database and results table if it does not exist.

    record_spin(db_path: str, outcome: str) -> None
        Insert a record into the results table. `outcome` should be
        either "win" or "lose".

    get_stats(db_path: str) -> dict[str, int]
        Return a dictionary summarizing the number of wins and losses.

Example:
    >>> init_db('game.db')
    >>> record_spin('game.db', 'win')
    >>> record_spin('game.db', 'lose')
    >>> get_stats('game.db')
    {'win': 1, 'lose': 1}
"""

from __future__ import annotations

import os
import sqlite3
from typing import Dict


def init_db(db_path: str) -> None:
    """Initialise the SQLite database.

    If the specified database file does not exist, this function will
    create it and set up a table called `results` with columns for an
    auto-incrementing ID, timestamp and outcome. If the table already
    exists, nothing happens.

    Args:
        db_path: The filesystem path to the database file.
    """
    need_create = not os.path.exists(db_path)
    conn = sqlite3.connect(db_path)
    try:
        if need_create:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    outcome TEXT NOT NULL CHECK(outcome IN ('win','lose'))
                )
                """
            )
            conn.commit()
    finally:
        conn.close()


def record_spin(db_path: str, outcome: str) -> None:
    """Record the outcome of a single spin.

    Args:
        db_path: The database file to write to.
        outcome: Either "win" or "lose". Any other value raises ValueError.
    """
    outcome = outcome.lower()
    if outcome not in {"win", "lose"}:
        raise ValueError("Outcome must be 'win' or 'lose'")
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("INSERT INTO results (outcome) VALUES (?)", (outcome,))
        conn.commit()
    finally:
        conn.close()


def get_stats(db_path: str) -> Dict[str, int]:
    """Return counts of wins and losses from the database.

    Args:
        db_path: The path to the database file.

    Returns:
        A dictionary with keys "win" and "lose" mapping to integer counts.
        If no records exist, both counts will be 0.
    """
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT outcome, COUNT(*) FROM results GROUP BY outcome"
        )
        counts = {"win": 0, "lose": 0}
        for outcome, count in cur:
            counts[outcome] = count
        return counts
    finally:
        conn.close()