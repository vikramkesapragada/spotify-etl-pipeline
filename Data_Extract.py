import json
import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import boto3
from datetime import datetime

def lambda_handler(event, context):
    # Spotify credentials from environment
    client_id = os.environ.get('client_id')
    client_secret = os.environ.get('client_secret')

    # Spotify Client Credentials Flow
    client_credentials_manager = SpotifyClientCredentials(
        client_id=client_id,
        client_secret=client_secret
    )
    sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)

    # Playlist info
    playlist_link = "https://open.spotify.com/playlist/5ABHKGoOzxkaa28ttQV9sE?si=uWWJtgMkS0awnNQjhSwLnw"
    playlist_URI = playlist_link.split("/")[-1].split("?")[0]

    # Fetch all tracks (handle pagination)
    all_tracks = []
    results = sp.playlist_tracks(playlist_URI, limit=100)
    all_tracks.extend(results['items'])

    while results['next']:
        results = sp.next(results)
        all_tracks.extend(results['items'])

    spotify_data = {
        "playlist_id": playlist_URI,
        "tracks": all_tracks
    }

    # Upload to S3 with timestamped filename
    s3_client = boto3.client('s3')
    filename = "spotify_raw_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".json"

    s3_client.put_object(
        Bucket="spotify-etl-project-vikram",
        Key="raw_data/to_processed/" + filename,
        Body=json.dumps(spotify_data)
    )

    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Uploaded {len(all_tracks)} tracks to S3", "filename": filename})
    }
