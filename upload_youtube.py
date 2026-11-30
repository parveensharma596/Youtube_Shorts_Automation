import json
import sys
import time
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

BASE_DIR = Path(r"D:\RamayanaShorts")
CLIENT_SECRETS_FILE = BASE_DIR / "client_secret.json"
TOKEN_FILE = BASE_DIR / "token.json"
QUEUE_FILE = BASE_DIR / "scripts_queue" / "day_001.json"
VIDEO_FILE = BASE_DIR / "output_videos" / "day_001_short.mp4"


def get_authenticated_service():
    if not CLIENT_SECRETS_FILE.exists():
        raise FileNotFoundError(f"Missing OAuth client file: {CLIENT_SECRETS_FILE}")

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CLIENT_SECRETS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    return build("youtube", "v3", credentials=creds)


def build_metadata(queue_data: dict) -> tuple[str, str, list[str]]:
    raw_title = (
        queue_data.get("title")
        or queue_data.get("hook")
        or "Unheard Ramayana Story | Day 001 #Shorts"
    ).strip()
    if "#shorts" not in raw_title.lower():
        suffix = " #Shorts"
        raw_title = f"{raw_title[: 100 - len(suffix)].rstrip()}{suffix}"
    title = raw_title[:100]

    base_desc = (
        queue_data.get("description")
        or queue_data.get("narration_text")
        or "An untold story from the Ramayana in Hindi."
    ).strip()
    description = f"{base_desc}\n\n#Ramayana #Shorts #HindiStories #Mythology"

    raw_tags = queue_data.get("tags")
    if isinstance(raw_tags, list) and raw_tags:
        tags = [str(t).strip() for t in raw_tags if str(t).strip()][:15]
    else:
        tags = ["Ramayana", "Shorts", "Hindi", "Mythology", "Unheard Stories"]

    return title, description, tags


def upload_video(youtube, video_path: Path, title: str, description: str, tags: list[str], privacy_status: str = "private") -> str:
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "24",  # Entertainment
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=1024 * 1024 * 2,  # 2 MB chunks
        resumable=True,
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    retries = 0
    max_retries = 5

    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                pct = int(status.progress() * 100)
                print(f"Uploading... {pct}%", flush=True)
        except HttpError as err:
            if err.resp.status in (500, 502, 503, 504) and retries < max_retries:
                retries += 1
                sleep_sec = 2**retries
                print(f"Transient HTTP {err.resp.status}; retrying in {sleep_sec}s...", flush=True)
                time.sleep(sleep_sec)
            else:
                raise

    video_id = response.get("id")
    if not video_id:
        raise RuntimeError(f"Upload succeeded without video ID: {response}")
    return video_id


def main():
    if not VIDEO_FILE.exists():
        print(f"Error: Rendered video not found at {VIDEO_FILE}", file=sys.stderr)
        sys.exit(1)

    if not QUEUE_FILE.exists():
        print(f"Error: Queue JSON not found at {QUEUE_FILE}", file=sys.stderr)
        sys.exit(1)

    queue_data = json.loads(QUEUE_FILE.read_text(encoding="utf-8"))

    if queue_data.get("status") == "uploaded" and queue_data.get("youtube_video_id"):
        print(f"Already uploaded: {queue_data['youtube_video_id']} (skipping)")
        return

    title, description, tags = build_metadata(queue_data)
    print(f"Title: {title}")
    print(f"Video: {VIDEO_FILE}")

    youtube = get_authenticated_service()
    # Start with "private" or "unlisted" for first-run check, then switch to "public" when ready
    video_id = upload_video(
        youtube=youtube,
        video_path=VIDEO_FILE,
        title=title,
        description=description,
        tags=tags,
        privacy_status="private",
    )

    print(f"Uploaded successfully! Video ID: {video_id}")
    print(f"Watch URL: https://www.youtube.com/shorts/{video_id}")

    queue_data["status"] = "uploaded"
    queue_data["youtube_video_id"] = video_id
    queue_data["youtube_url"] = f"https://www.youtube.com/shorts/{video_id}"
    QUEUE_FILE.write_text(
        json.dumps(queue_data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Updated {QUEUE_FILE}")


if __name__ == "__main__":
    main()