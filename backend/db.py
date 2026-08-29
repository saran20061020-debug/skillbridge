"""
MySQL connection helper for the SkillBridge backend.

Uses PyMySQL with DictCursor so query results come back as plain
dictionaries (easy to drop straight into jsonify()).
"""

import os
from contextlib import contextmanager

import pymysql
import pymysql.cursors


def get_connection():
    return pymysql.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        port=int(os.environ.get("MYSQL_PORT", 3306)),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ.get("MYSQL_DB", "skillbridge"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


@contextmanager
def db_cursor(commit=False):
    """
    Usage:
        with db_cursor() as cursor:
            cursor.execute("SELECT ...")
            rows = cursor.fetchall()

        with db_cursor(commit=True) as cursor:
            cursor.execute("INSERT ...")
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
