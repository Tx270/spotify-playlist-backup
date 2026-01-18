from typing import Dict, Any, List
import time
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from spotipy.exceptions import SpotifyException
from db import SpotifyDB
import os
from dotenv import load_dotenv


load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")


def create_spotify_client() -> spotipy.Spotify:
    return spotipy.Spotify(
        auth_manager=SpotifyClientCredentials(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
        )
    )


def spotify_call_with_retry(func, *args, retries: int = 5, **kwargs):
    for attempt in range(retries):
        try:
            return func(*args, **kwargs)
        except SpotifyException as e:
            if e.http_status == 429:
                retry_after = int(e.headers.get("Retry-After", 1))
                time.sleep(retry_after)
            else:
                raise
    raise RuntimeError("Spotify API retry limit exceeded")


def fetch_playlist_metadata(sp: spotipy.Spotify, playlist_id: str) -> dict:
    return spotify_call_with_retry(sp.playlist, playlist_id)


def fetch_playlist_items(
    sp: spotipy.Spotify, playlist_url: str
) -> List[Dict[str, Any]]:
    items = []
    limit = 100
    offset = 0

    while True:
        response = spotify_call_with_retry(
            sp.playlist_items,
            playlist_id=playlist_url,
            limit=limit,
            offset=offset,
        )

        batch = response["items"]
        if not batch:
            break

        items.extend(batch)
        offset += len(batch)

        if len(batch) < limit:
            break

    return items


def build_track_data(item: Dict[str, Any]) -> Dict[str, Any]:
    track = item["track"]

    return {
        "track": {
            "id": track["id"],
            "name": track["name"],
            "duration_ms": track["duration_ms"],
            "explicit": track["explicit"],
            "popularity": track["popularity"],
            "added_at": item.get("added_at"),
        },
        "album": {
            "id": track["album"]["id"],
            "name": track["album"]["name"],
            "release_date": track["album"]["release_date"],
        },
        "artists": [
            {
                "id": artist["id"],
                "name": artist["name"],
            }
            for artist in track["artists"]
        ],
    }


def chunked(items: List[str], size: int):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def enrich_artists(sp: spotipy.Spotify, db: SpotifyDB) -> None:
    artist_ids = db.get_artists_to_enrich()

    for batch in chunked(artist_ids, 50):
        response = spotify_call_with_retry(sp.artists, batch)

        for artist_data in response["artists"]:
            if artist_data is None:
                continue

            db.update_artist_details(artist_data)


def main(playlist_id: str) -> None:
    sp = create_spotify_client()

    playlist_meta = fetch_playlist_metadata(sp, playlist_id)
    playlist_name = playlist_meta["name"]
    print(playlist_meta)

    playlist_items = fetch_playlist_items(sp, "https://open.spotify.com/playlist/" + playlist_id)

    track_data_list = []

    for item in playlist_items:
        track = item.get("track")
        if not track or not track.get("id"):
            continue

        track_data_list.append(build_track_data(item))

    if not track_data_list:
        return

    with SpotifyDB("playlist.db", "schema.sql") as db:
        db.set_metadata("playlist_name", playlist_name)
        db.save_tracks_batch(track_data_list)

        if db.get_artists_to_enrich():
            enrich_artists(sp, db)
