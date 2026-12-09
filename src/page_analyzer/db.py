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
        cur.execute(
            """
            SELECT
                urls.id,
                urls.name,
                latest_checks.status_code AS last_check_status_code,
                latest_checks.created_at AS last_check_created_at
            FROM urls
            LEFT JOIN (
                SELECT DISTINCT ON (url_id)
                    url_id,
                    status_code,
                    created_at
                FROM url_checks
                ORDER BY url_id, id DESC
            ) AS latest_checks ON urls.id = latest_checks.url_id
            ORDER BY urls.id DESC
            """
        )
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


def insert_url_check(
    conn,
    url_id,
    created_at,
    status_code=None,
    h1=None,
    title=None,
    description=None,
):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO url_checks (url_id, status_code, h1, title, description, created_at) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (url_id, status_code, h1, title, description, created_at),
        )
    conn.commit()


def get_url_checks(conn, url_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, status_code, h1, title, description, created_at "
            "FROM url_checks WHERE url_id = %s ORDER BY id DESC",
            (url_id,),
        )
        return cur.fetchall()
