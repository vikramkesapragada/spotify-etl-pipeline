import json
import boto3
from datetime import datetime
from io import StringIO
import pandas as pd

# Extract album info
def album(data):
    album_list = []
    for row in data['tracks']:
        track = row
        if 'track' in row:
            track = row['track']
        album = track['album']
        album_element = {
            'album_id': album['id'],
            'name': album['name'],
            'release_date': album['release_date'],
            'total_tracks': album['total_tracks'],
            'url': album['external_urls']['spotify']
        }
        album_list.append(album_element)
    return album_list

# Extract artist info
def artist(data):
    artist_list = []
    for row in data['tracks']:
        track = row
        if 'track' in row:
            track = row['track']
        for artist_obj in track['artists']:
            artist_list.append({
                'artist_id': artist_obj['id'],
                'artist_name': artist_obj['name'],
                'external_url': artist_obj['href']
            })
    return artist_list

# Extract song info
def songs(data):
    song_list = []
    for row in data['tracks']:
        track = row
        if 'track' in row:
            track = row['track']
        song_list.append({
            'song_id': track['id'],
            'song_name': track['name'],
            'duration_ms': track['duration_ms'],
            'url': track['external_urls']['spotify'],
            'popularity': track['popularity'],
            'song_added': row.get('added_at', None),
            'album_id': track['album']['id'],
            'artist_id': track['artists'][0]['id']
        })
    return song_list

def lambda_handler(event, context):

    s3 = boto3.client('s3')
    Bucket = "spotify-etl-project-vikram"
    Key = "raw_data/to_processed/"

    spotify_data_files = []
    spotify_keys = []

    # List and load JSON files from S3
    response = s3.list_objects_v2(Bucket=Bucket, Prefix=Key)
    for file in response.get('Contents', []):
        file_key = file['Key']
        if file_key.endswith(".json"):
            obj = s3.get_object(Bucket=Bucket, Key=file_key)
            json_content = json.loads(obj['Body'].read())
            spotify_data_files.append(json_content)
            spotify_keys.append(file_key)

    for data in spotify_data_files:
        # Extract
        album_list = album(data)
        artist_list = artist(data)
        song_list = songs(data)

        # Convert to DataFrames
        album_df = pd.DataFrame(album_list).drop_duplicates(subset=['album_id'])
        artist_df = pd.DataFrame(artist_list).drop_duplicates(subset=['artist_id'])
        song_df = pd.DataFrame(song_list)

        # Convert dates with mixed formats
        album_df['release_date'] = pd.to_datetime(album_df['release_date'], errors='coerce', format='mixed')
        song_df['song_added'] = pd.to_datetime(song_df['song_added'], errors='coerce', format='mixed')

        # Upload to S3
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        s3.put_object(
            Bucket=Bucket,
            Key=f"transformed_data/songs_data/songs_transformed_{timestamp}.csv",
            Body=song_df.to_csv(index=False)
        )
        s3.put_object(
            Bucket=Bucket,
            Key=f"transformed_data/album_data/album_transformed_{timestamp}.csv",
            Body=album_df.to_csv(index=False)
        )
        s3.put_object(
            Bucket=Bucket,
            Key=f"transformed_data/artist_data/artist_transformed_{timestamp}.csv",
            Body=artist_df.to_csv(index=False)
        )

    # -------------------------
    # MOVE RAW FILES TO PROCESSED
    # -------------------------
    s3_resource = boto3.resource('s3')

    for key in spotify_keys:
        copy_source = {
            'Bucket': Bucket,
            'Key': key
        }
        # copy file to processed folder
        s3_resource.meta.client.copy(
            copy_source,
            Bucket,
            'raw_data/processed/' + key.split("/")[-1]
        )
        # delete original file
        s3_resource.Object(Bucket, key).delete()

    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Processed {len(spotify_data_files)} JSON files and moved them to processed/ "})
    }
