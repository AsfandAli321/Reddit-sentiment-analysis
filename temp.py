import sqlite3
from contextlib import closing
from pathlib import Path
from database import get_connection  # adjust to your module name



with closing(get_connection()) as conn, conn:
    conn.execute("DROP TABLE IF EXISTS sentiment_results")