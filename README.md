Introduction

In this project, we build an ETL (Extract, Transform, Load) pipeline using the Spotify API on AWS. The pipeline retrieves playlist data from the Spotify API, transforms it into a clean tabular format, and stores it in AWS services for querying and analysis.

Architecture

## Architecture Diagram
![Spotify ETL Architecture](https://raw.githubusercontent.com/vikramkesapragada/spotify-etl-pipeline/main/spotify_pipeline.png)


About Dataset/API

The Spotify API provides metadata about artists, albums, playlists, and tracks.
In this project, we focus on playlist-level data containing:

Artist information

Album details

Track metadata

Services Used

S3 (Simple Storage Service):
Amazon S3 is used as the data lake to store raw JSON files and transformed CSV outputs.

AWS Lambda:
AWS Lambda functions are used for both extract and transform steps of the pipeline.

Extract Lambda → Calls Spotify API and stores raw data in S3

Transform Lambda → Cleans and transforms data into album, artist, and song tables

CloudWatch:
Amazon CloudWatch triggers the Lambda function on a weekly schedule and monitors logs for execution.

Glue Crawler:
AWS Glue Crawler scans transformed data in S3, detects schema, and creates tables in the Glue Data Catalog.

Data Catalog:
AWS Glue Data Catalog stores metadata for the transformed data, making it indexable and queryable.

Amazon Athena:
Amazon Athena is used to run SQL queries on the transformed dataset stored in S3 via the Glue Catalog.

Install Packages

Required Python packages for local testing:

pip install pandas  
pip install numpy  
pip install spotipy

Project Execution Flow

Extract Data from API → Lambda Trigger → Store Raw Data in S3 → Trigger Transform Lambda → Transform Data → Store Transformed CSVs → Glue Crawler Updates Catalog → Query Using Athena
