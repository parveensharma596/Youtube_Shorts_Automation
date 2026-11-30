# YouTube Shorts Upload Automation

Automated Python script (`upload_youtube.py`) to upload vertical videos (`1080x1920`, `9:16`) as YouTube Shorts using the YouTube Data API v3.

## Prerequisites

1. Create a project in Google Cloud Console and enable the YouTube Data API v3.
2. Create OAuth 2.0 Client ID credentials (Desktop app) and download the JSON file as `client_secret.json` in the project root (ignored by `.gitignore`).
3. Install dependencies: `pip install -r requirements.txt`

## Usage

python upload_youtube.py --file path/to/short.mp4 --title "Your Title #Shorts" --description "Description" --privacy private