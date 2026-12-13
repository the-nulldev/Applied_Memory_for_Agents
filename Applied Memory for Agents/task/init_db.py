import os

import psycopg
from dotenv import load_dotenv


SCHEMA = """
         CREATE EXTENSION IF NOT EXISTS vector;

         CREATE TABLE IF NOT EXISTS threads (
                                                id TEXT PRIMARY KEY,
                                                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                summary TEXT,
                                                summary_through_seq INTEGER NOT NULL DEFAULT 0
         );

         CREATE TABLE IF NOT EXISTS messages (
                                                 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                                                 thread_id TEXT NOT NULL REFERENCES threads(id),
                                                 seq INTEGER NOT NULL CHECK (seq > 0),
                                                 role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                                                 content TEXT NOT NULL,
                                                 timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                 UNIQUE (thread_id, seq)
         );

         CREATE TABLE IF NOT EXISTS memories (
                                                 id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                                                 content TEXT NOT NULL,
                                                 source_thread_id TEXT NOT NULL REFERENCES threads(id),
                                                 status TEXT NOT NULL DEFAULT 'active'
                                                     CHECK (status IN ('active', 'superseded', 'invalidated')),
                                                 embedding VECTOR(1536) NOT NULL,
                                                 embedding_model TEXT NOT NULL,
                                                 supersedes_id BIGINT UNIQUE REFERENCES memories(id),
                                                 created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
         );
             
         """


def main() -> None:
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise SystemExit("Set DATABASE_URL before initializing the database.")

    try:
        with psycopg.connect(database_url) as conn:
            with conn.cursor() as cursor:
                cursor.execute(SCHEMA)
    except psycopg.Error as error:
        raise SystemExit(
            f"Database initialization failed: {error}"
        ) from error

    print("Database initialized successfully.")


if __name__ == "__main__":
    main()
