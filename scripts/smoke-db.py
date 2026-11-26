"""Disposable PostgreSQL compatibility check without persistent application tables."""

import os

import psycopg


def main() -> None:
    dsn = os.environ.get("RULEFORK_DATABASE_URL", "postgresql://rulefork:local_only@127.0.0.1:55432/rulefork")
    with psycopg.connect(dsn) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version()")
            version = cursor.fetchone()[0]
            if "PostgreSQL 18" not in version:
                raise RuntimeError("POSTGRES_VERSION_MISMATCH")
            cursor.execute("CREATE TEMPORARY TABLE rf_smoke (n integer NOT NULL)")
            cursor.execute("INSERT INTO rf_smoke (n) VALUES (%s)", (42,))
            cursor.execute("SELECT n FROM rf_smoke")
            assert cursor.fetchone()[0] == 42
        connection.rollback()
    with psycopg.connect(dsn) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT to_regclass('rf_smoke')")
            assert cursor.fetchone()[0] is None
    print("PostgreSQL 18 parameterized temporary transaction and rollback: PASS")


if __name__ == "__main__":
    main()
