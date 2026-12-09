import os

import psycopg
from psycopg.rows import dict_row


def get_connection():
    database_url = os.getenv("DATABASE_URL")
    return psycopg.connect(database_url, row_factory=dict_row)


def get_url_by_name(conn, name):
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, created_at FROM urls WHERE name = %s", (name,))
        return cur.fetchone()


def get_url_by_id(conn, url_id):
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, created_at FROM urls WHERE id = %s", (url_id,))
        return cur.fetchone()


def get_all_urls(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, created_at FROM urls ORDER BY id DESC")
        return cur.fetchall()


def insert_url(conn, name, created_at):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO urls (name, created_at) VALUES (%s, %s) RETURNING id",
            (name, created_at),
        )
        row = cur.fetchone()
    conn.commit()
    return row["id"]
