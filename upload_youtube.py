import argparse
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
PROJECT_DIR = Path(__file__).resolve().parent
CLIENT_SECRET_FILE = PROJECT_DIR / "client_secret.json"
TOKEN_FILE = PROJECT_DIR / "token.json"
DEFAULT_VIDEO = PROJECT_DIR / "output_videos" / "jamvanta_short_1080x1920.mp4"


def get_authenticated_service():
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET_FILE.exists():
                raise FileNotFoundError(f"Missing {CLIENT_SECRET_FILE}")
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def upload_video(video_path: Path, title: str, description: str, tags: list, privacy: str):
    if not video_path.exists():
        raise FileNotFoundError(f"Rendered video not found at {video_path}")
    youtube = get_authenticated_service()
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "22",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    print(f"Uploading {video_path.name} ({privacy})...")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    vid = response.get("id")
    print(f"Upload complete! Video ID: {vid}")
    print(f"Watch URL: https://youtube.com/shorts/{vid}")


def main():
    parser = argparse.ArgumentParser(description="Upload a Short to YouTube")
    parser.add_argument("--file", type=Path, default=DEFAULT_VIDEO)
    parser.add_argument("--title", default="Jamvanta - Ramayana Short #Shorts")
    parser.add_argument("--description", default="Story of Jamvanta in Hindi #Ramayana #Shorts")
    parser.add_argument("--tags", default="Ramayana,Jamvanta,Shorts,IndianMythology,Hindi")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    args = parser.parse_args()
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    upload_video(args.file, args.title, args.description, tags, args.privacy)


if __name__ == "__main__":
    main()