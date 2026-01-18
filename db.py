import os
import sqlite3
from typing import Optional, Dict, Any, List


class SpotifyDB:
    def __init__(self, db_path: str, schema_path: str):
        self.db_path = db_path
        self.schema_path = schema_path
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

    def __enter__(self):
        self.init_database()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.conn.rollback()
        else:
            self.conn.commit()
        self.close()
        return False

    def init_database(self) -> None:
        db_exists = os.path.exists(self.db_path)

        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON;")

        if not db_exists:
            with open(self.schema_path, "r", encoding="utf-8") as f:
                self.cursor.executescript(f.read())

    def close(self) -> None:
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

    def get_artists_to_enrich(self, limit: int | None = None) -> list[str]:
        sql = """
        SELECT artist_id
        FROM artists
        WHERE artist_followers IS NULL
           OR artist_popularity IS NULL
        """

        if limit:
            rows = self.cursor.execute(sql + " LIMIT ?", (limit,)).fetchall()
        else:
            rows = self.cursor.execute(sql).fetchall()

        return [row[0] for row in rows]

    def set_metadata(self, key: str, value: str) -> None:
        self.cursor.execute(
            """
            INSERT OR REPLACE INTO metadata (key, value)
            VALUES (?, ?)
            """,
            (key, value),
        )

    def get_metadata(self, key: str) -> str | None:
        row = self.cursor.execute(
            "SELECT value FROM metadata WHERE key = ?",
            (key,),
        ).fetchone()

        return row[0] if row else None

    def save_tracks_batch(self, tracks: List[Dict[str, Any]]) -> None:
        albums = {}
        artists = {}
        track_rows = []
        track_artist_rows = []

        for data in tracks:
            album = data["album"]
            track = data["track"]

            albums[album["id"]] = (
                album["id"],
                album["name"],
                album.get("release_date"),
            )

            track_rows.append(
                (
                    track["id"],
                    track["name"],
                    track.get("duration_ms"),
                    1 if track.get("explicit") else 0,
                    track.get("popularity"),
                    album["id"],
                    track.get("added_at"),
                )
            )

            for artist in data["artists"]:
                artists[artist["id"]] = (artist["id"], artist["name"])
                track_artist_rows.append((track["id"], artist["id"]))

        self.cursor.executemany(
            """
            INSERT INTO albums (album_id, album_name, album_release_date)
            VALUES (?, ?, ?)
            ON CONFLICT(album_id) DO UPDATE SET
                album_name = excluded.album_name,
                album_release_date = excluded.album_release_date
            """,
            albums.values(),
        )

        self.cursor.executemany(
            """
            INSERT INTO artists (artist_id, artist_name)
            VALUES (?, ?)
            ON CONFLICT(artist_id) DO UPDATE SET
                artist_name = excluded.artist_name
            """,
            artists.values(),
        )

        self.cursor.executemany(
            """
            INSERT INTO tracks (
                track_id,
                track_name,
                track_duration,
                track_is_explicit,
                track_popularity,
                album_id,
                added_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(track_id) DO UPDATE SET
                track_name = excluded.track_name,
                track_duration = excluded.track_duration,
                track_is_explicit = excluded.track_is_explicit,
                track_popularity = excluded.track_popularity,
                album_id = excluded.album_id
            """,
            track_rows,
        )

        self.cursor.executemany(
            """
            INSERT OR IGNORE INTO track_artists (track_id, artist_id)
            VALUES (?, ?)
            """,
            track_artist_rows,
        )


    def update_artist_details(self, artist_data: Dict[str, Any]) -> None:
        artist_id = artist_data["id"]

        self.cursor.execute(
            """
            UPDATE artists
            SET artist_followers = ?,
                artist_popularity = ?
            WHERE artist_id = ?
            """,
            (
                artist_data.get("followers", {}).get("total"),
                artist_data.get("popularity"),
                artist_id,
            ),
        )

        for genre_name in artist_data.get("genres", []):
            self.cursor.execute(
                """
                INSERT INTO genres (genre_name)
                VALUES (?)
                ON CONFLICT(genre_name) DO NOTHING
                """,
                (genre_name,),
            )

            self.cursor.execute(
                """
                INSERT OR IGNORE INTO artist_genres (artist_id, genre_id)
                SELECT ?, genre_id
                FROM genres
                WHERE genre_name = ?
                """,
                (artist_id, genre_name),
            )

