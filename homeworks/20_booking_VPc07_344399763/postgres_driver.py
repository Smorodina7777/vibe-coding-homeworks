import os
from contextlib import closing, contextmanager
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


@contextmanager
def transaction():
    load_dotenv(Path(__file__).with_name(".env"))
    with closing(psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "booking"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5,
    )) as connection:
        with connection, connection.cursor() as cursor:
            yield cursor
