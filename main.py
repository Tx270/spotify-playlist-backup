from core import main
from db import SpotifyDB


with SpotifyDB("playlist.db", "schema.sql") as db:
    id = db.get_metadata("playlist_id")
    if not id:
        print("No exported playlist found")
        print("Please provide a public playlist id:")
        id = input()
        print("Exporting the playlist...")
        db.set_metadata("playlist_id", id)
    else:
        print(f"Exported playlist {db.get_metadata("playlist_name")} found, will update instead of downloading")
        print("If you want to export another playlist delete or move the playlist.db file")
        print("Updating the database...")

main(id)
print("All operations finished!")
