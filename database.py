import sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd

DB_PATH = Path("jobmarketanalyzer.db")


def get_connection():
    # DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with closing(get_connection()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                post_id TEXT NOT NULL,
                keyword TEXT NOT NULL,
                subreddit TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT,
                url TEXT NOT NULL,
                published_at TEXT,
                fetched_at TEXT NOT NULL,
                PRIMARY KEY (post_id, keyword)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS sentiment_results (
                post_id TEXT NOT NULL,
                keyword TEXT NOT NULL,
                subreddit TEXT NOT NULL,
                sentiment_label TEXT NOT NULL,
                confidence REAL NOT NULL,
                model_name TEXT NOT NULL,
                analyzed_at TEXT NOT NULL,
                PRIMARY KEY (post_id, keyword)
            )
            """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS fetchlayer_posts (
                post_id TEXT NOT NULL,
                subreddit TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT,
                url TEXT NOT NULL,
                published_at TEXT,
                fetched_at TEXT NOT NULL,
                PRIMARY KEY (post_id)
            )

        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS summaries (
                id INTEGER PRIMARY KEY,
                summary_type TEXT NOT NULL,
                keyword TEXT NOT NULL DEFAULT = '',
                subreddits TEXT NOT NULL,
                sample_size INTEGER,
                model TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                body TEXT NOT NULL,
            )

        """)


def save_posts(posts):
    if not posts:
        return
    with closing(get_connection()) as conn, conn:
        conn.executemany("""
            INSERT INTO posts (
                post_id, keyword, subreddit, title, body,
                url, published_at, fetched_at
            )
            VALUES (
                :post_id, :keyword, :subreddit, :title, :body,
                :url, :published_at, :fetched_at
            )
            ON CONFLICT(post_id, keyword) DO NOTHING
        """, posts)


def save_sentiment_results(posts):
    if not posts:
        return
    with closing(get_connection()) as conn, conn:
        conn.executemany("""
            INSERT OR IGNORE INTO sentiment_results (
                post_id, keyword, subreddit, sentiment_label,
                confidence, model_name, analyzed_at
            )
            VALUES (
                :post_id, 'na', :subreddit, :sentiment_label,
                :confidence, :model_name, :analyzed_at
            )
        """, posts)



def load_posts(subreddits):
    if not subreddits:
        with closing(get_connection()) as conn:
            return pd.read_sql_query("SELECT * FROM posts WHERE 0", conn)

    placeholders = ", ".join("?" for _ in subreddits)

    query = f"""
        SELECT *
        FROM posts
        WHERE subreddit IN ({placeholders})
        ORDER BY published_at DESC
    """

    with closing(get_connection()) as conn:
        return pd.read_sql_query(
            query,
            conn,
            params=list(subreddits)
        )




def load_sentiment_results(subreddits=None):
    if subreddits is None:
        with closing(get_connection()) as conn:
            return pd.read_sql_query("SELECT * FROM sentiment_results", conn)
    if not subreddits:
        with closing(get_connection()) as conn:
            return pd.read_sql_query("SELECT * FROM sentiment_results WHERE 0", conn)
        
    placeholders = ", ".join("?" for _ in subreddits)
    with closing(get_connection()) as conn:
        return pd.read_sql_query(
            f"SELECT * FROM sentiment_results WHERE subreddit IN ({placeholders})",
            conn,
            params=list(subreddits),
        )




def save_fetchlayer_posts(posts):
    if not posts:
        return
    with closing(get_connection()) as conn, conn:
        conn.executemany("""
            INSERT INTO fetchlayer_posts (
                post_id,  subreddit, title, body,
                url, published_at, fetched_at
            )
            VALUES (
                :post_id, :subreddit, :title, :body,
                :url, :published_at, :fetched_at
            )
            ON CONFLICT(post_id) DO NOTHING
        """, posts)


# def load_fetchlayer_posts(subreddits=None):
#     if subreddits is None:
#         with closing(get_connection()) as conn:
#             return pd.read_sql_query("SELECT * FROM fetchlayer_posts", conn)
#     if not subreddits:
#         with closing(get_connection()) as conn:
#             return pd.read_sql_query("SELECT * FROM fetchlayer_posts WHERE 0", conn)

#     placeholders = ", ".join("?" for _ in subreddits)

#     query = f"""
#         SELECT *
#         FROM fetchlayer_posts
#         WHERE subreddit IN ({placeholders})
#         ORDER BY published_at DESC
#     """

#     with closing(get_connection()) as conn:
#         return pd.read_sql_query(
#             query,
#             conn,
#             params=list(subreddits)
#         )

def load_fetchlayer_posts(subreddits=None):
    if isinstance(subreddits,str):
        raise TypeError( "subreddits must be a iterable of strings, not a single str")
    
    if subreddits is not None:
        subreddits_list = list(subreddits)
        if not subreddits_list:
            query = """SELECT * FROM fetchlayer_posts WHERE 0"""
            params = []
        else:
            placeholders = ", ".join("?" for _ in subreddits)
            query = f"""SELECT * FROM fetchlayer_posts WHERE SUBREDDIT IN ({placeholders})"""
            params = subreddits_list
    else:
        query = """SELECT * FROM fetchlayer_posts"""
        params = []
    with closing(get_connection()) as conn:
        return pd.read_sql_query(query,conn,params=params)



def save_summary(summary_db):
    if not summary_db:
        return
    with closing(get_connection()) as conn, conn:
        conn.execute(
            """
            INSERT INTO summaries (
            summary_type, keyword, subreddits, sample_size, model, created_at, body
            )
            VALUES (
            :summary_type, :keyword, :subreddits, :sample_size, :model, :created_at, :body)
            """, summary_db
        )


                #     id INTEGER PRIMARY KEY,
                # summary_type TEXT NOT NULL,
                # keyword TEXT NOT NULL DEFAULT = '',
                # subreddits TEXT NOT NULL,
                # sample_size INTEGER,
                # model TEXT,
                # created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                # body TEXT NOT NULL,
def load_summary(summary_type, keyword=""):
    query = """
        SELECT body
        FROM summaries
        WHERE summary_Type = ? AND keyword = ?
        ORDER BY id DESC LIMIT 1
        """
    params = (summary_type,keyword)
    with closing(get_connection()) as conn:
        row = conn.execute(query, params).fetchone()
        return row[0] if row else None