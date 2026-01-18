# Spotify Playlist Exporter

A Python script that exports a list of tracks from a **public** Spotify playlist into a local *SQLite* database file using the [Spotify Web API](https://developer.spotify.com/documentation/web-api) through [spotipy](https://github.com/spotipy-dev/spotipy) along with some basic album, artist and genre data that this api provides. **This script does not download the audio files**, only a list of songs.

## Why use this?

You can use this script for example to *analyse* a playlist yourself. This script outputs a simple relational database you can query for stats about the playlist. Also use this as a *backup* for your Spotify playlists.

### Some example queries
#### 1. Get all unique genres on the playlist
```sql
SELECT genre_name
FROM genres
ORDER BY genre_name;
```
#### 2. Get the total lenght of the playlist
```sql
SELECT SUM(track_duration) / 3600000.0 AS total_hours -- miliseconds to hours
FROM tracks;
```
#### 3. Get all artist with `Metal` in their generes
```sql
SELECT a.artist_id, a.artist_name
FROM artists a
JOIN artist_genres ag ON ag.artist_id = a.artist_id
JOIN genres g ON g.genre_id = ag.genre_id
WHERE g.genre_name = 'metal'
ORDER BY a.artist_name;
```
#### 4. Get 20 oldest songs
```sql
SELECT
  t.track_name,
  a.album_name,
  a.album_release_date
FROM tracks t
JOIN albums a ON a.album_id = t.album_id
ORDER BY substr(a.album_release_date, 1, 4) ASC
LIMIT 20;
```

## Requirements

- Python 3.10+
- **Spotify Developer account**

Python dependencies:
- spotipy
- python-dotenv

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Tx270/spotify-playlist-exporter.git
cd spotify-playlist-exporter
```

### 2. Create a `.env` file with your Spotify developer account details.
```bash
cp .env.example .env
```
You have to create an app in your [dashboard](https://developer.spotify.com/dashboard) and fill in the app client id and secret

### 3. Create a virtual env *(optional)*
```bash
python -m venv venv
source venv/bin/activate
```

### 4. Install the dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the script
```bash
python3 main.py
```
