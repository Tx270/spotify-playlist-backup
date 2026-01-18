CREATE TABLE "tracks" (
  "track_id" TEXT NOT NULL,
  "track_name" TEXT NOT NULL,
  "track_duration" INTEGER,
  "track_is_explicit" INTEGER,
  "track_popularity" INTEGER,
  "added_at" TEXT,
  "album_id" TEXT,
  PRIMARY KEY("track_id"),
  FOREIGN KEY("album_id") REFERENCES "albums"("album_id")
);

CREATE TABLE "artists" (
  "artist_id" TEXT NOT NULL,
  "artist_name" TEXT NOT NULL,
  "artist_followers" INTEGER,
  "artist_popularity" INTEGER,
  PRIMARY KEY("artist_id")
);

CREATE TABLE "albums" (
  "album_id" TEXT NOT NULL,
  "album_name" TEXT NOT NULL,
  "album_release_date" TEXT,
  PRIMARY KEY("album_id")
);

CREATE TABLE "genres" (
  "genre_id" INTEGER NOT NULL,
  "genre_name" TEXT NOT NULL UNIQUE,
  PRIMARY KEY("genre_id" AUTOINCREMENT)
);

-- track <-> artist (many-to-many)
CREATE TABLE "track_artists" (
  "track_id" TEXT NOT NULL,
  "artist_id" TEXT NOT NULL,
  PRIMARY KEY("track_id", "artist_id"),
  FOREIGN KEY("track_id") REFERENCES "tracks"("track_id"),
  FOREIGN KEY("artist_id") REFERENCES "artists"("artist_id")
);

-- artist <-> genre (many-to-many)
CREATE TABLE "artist_genres" (
  "artist_id" TEXT NOT NULL,
  "genre_id" INTEGER NOT NULL,
  PRIMARY KEY("artist_id", "genre_id"),
  FOREIGN KEY("artist_id") REFERENCES "artists"("artist_id"),
  FOREIGN KEY("genre_id") REFERENCES "genres"("genre_id")
);

CREATE TABLE IF NOT EXISTS metadata (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
