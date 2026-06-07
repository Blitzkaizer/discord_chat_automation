import os
import json
import socket
import shutil
from typing import Dict, List
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly"
]

class YouTubeUploader:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_path = os.path.join(base_dir, "config.json")
        else:
            self.config_path = config_path

        self.client_secrets_file = "client_secret.json"
        self.credentials_file = "youtube_credentials.json"
        self.privacy_status = "private"
        self.made_for_kids = False
        
        self.load_config()
        
        # Resolve files relative to project root
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.client_secrets_file = os.path.join(self.base_dir, self.client_secrets_file)
        self.credentials_file = os.path.join(self.base_dir, self.credentials_file)

        # Proactively reuse existing credentials if available
        self.copy_existing_credentials()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    yt_config = config.get("youtube", {})
                    self.client_secrets_file = yt_config.get("client_secrets_file", "client_secret.json")
                    self.credentials_file = yt_config.get("credentials_file", "youtube_credentials.json")
                    self.privacy_status = yt_config.get("privacy_status", "private")
                    self.made_for_kids = yt_config.get("self_declared_made_for_kids", False)
            except Exception as e:
                print(f"Error loading config.json: {e}")

    def copy_existing_credentials(self):
        """Attempts to copy YouTube OAuth credentials from the previous auto-news-video project directory."""
        source_dir = "E:\\auto-news-video"
        if os.path.exists(source_dir):
            for filename in ["client_secret.json", "youtube_credentials.json"]:
                src = os.path.join(source_dir, filename)
                dest = os.path.join(self.base_dir, filename)
                if os.path.exists(src) and not os.path.exists(dest):
                    try:
                        print(f"Reusing existing YouTube credential: copying {filename} from {source_dir}...")
                        shutil.copy2(src, dest)
                    except Exception as e:
                        print(f"Warning: Failed to copy {filename} from {source_dir}: {e}")

    def get_credentials(self):
        """Authenticates with YouTube API. Caches credentials to avoid manual intervention on subsequent runs."""
        creds = None
        
        # Load cached credentials if they exist
        if os.path.exists(self.credentials_file):
            try:
                creds = Credentials.from_authorized_user_file(self.credentials_file, SCOPES)
                # Verify that all required scopes are present in the loaded credentials
                if creds and creds.scopes:
                    missing_scopes = [s for s in SCOPES if s not in creds.scopes]
                    if missing_scopes:
                        print(f"Cached credentials missing required scopes: {missing_scopes}. Re-authenticating...")
                        creds = None
            except Exception as e:
                print(f"Error loading cached credentials: {e}. Re-authenticating...")
                creds = None

        # If credentials don't exist or are invalid, refresh them or get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("YouTube credentials expired. Refreshing token automatically...")
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Failed to refresh token: {e}. Need to authorize again.")
                    creds = None
            
            if not creds:
                # We need to run the manual OAuth consent flow
                if not os.path.exists(self.client_secrets_file):
                    print("\n" + "="*80)
                    print("CRITICAL ERROR: YouTube client_secret.json was not found!")
                    print(f"Please place your client secret file at: {self.client_secrets_file}")
                    print("\nHow to get client_secret.json:")
                    print("1. Go to the Google Cloud Console (https://console.cloud.google.com/)")
                    print("2. Create a project and search for the 'YouTube Data API v3'. Enable it.")
                    print("3. Go to 'APIs & Services' > 'OAuth consent screen'. Configure it (choose External, add Test Users).")
                    print("4. Go to 'Credentials' > 'Create Credentials' > 'OAuth client ID'.")
                    print("5. Choose application type 'Desktop app', name it, and click Create.")
                    print("6. Download the JSON file and rename it to 'client_secret.json' in the project directory.")
                    print("="*80 + "\n")
                    raise FileNotFoundError(f"Missing {self.client_secrets_file}")

                print("\nInitiating one-time manual YouTube login...")
                print("A web browser window will open shortly to request authorization.")
                print("Once authorized, subsequent uploads will be 100% automated.\n")
                
                # Run local server flow
                flow = InstalledAppFlow.from_client_secrets_file(self.client_secrets_file, SCOPES)
                
                try:
                    creds = flow.run_local_server(port=0)
                except socket.error as e:
                    print(f"Socket error running local server: {e}")
                    raise e
                
                # Save credentials for next run
                with open(self.credentials_file, "w", encoding="utf-8") as f:
                    f.write(creds.to_json())
                print("YouTube authorization successful! Credentials saved.")
                
        return creds

    def check_video_exists(self, title: str) -> bool:
        """Checks if a video with the exact title already exists in the channel's uploads."""
        try:
            creds = self.get_credentials()
            youtube = build("youtube", "v3", credentials=creds)
            
            # Get the channel's uploads playlist ID
            channels_response = youtube.channels().list(
                mine=True,
                part="contentDetails"
            ).execute()
            
            if not channels_response.get("items"):
                return False
                
            uploads_playlist_id = channels_response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
            
            # Get the last 5 uploaded videos
            playlist_response = youtube.playlistItems().list(
                playlistId=uploads_playlist_id,
                part="snippet",
                maxResults=5
            ).execute()
            
            # Check if any video has the same title
            for item in playlist_response.get("items", []):
                uploaded_title = item["snippet"]["title"]
                if title.strip().lower() == uploaded_title.strip().lower():
                    return True
        except Exception as e:
            print(f"Warning: Failed to check if video exists on YouTube: {e}")
            
        return False

    def upload_video(self, video_path: str, title: str, description: str, tags: List[str] = None) -> str:
        """
        Uploads a video to YouTube with specified metadata.
        Uses chunked media upload to track progress.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")

        creds = self.get_credentials()
        youtube = build("youtube", "v3", credentials=creds)

        body = {
            "snippet": {
                "title": title[:100],  # YouTube titles max out at 100 chars
                "description": description[:5000],  # Description max 5000 chars
                "tags": tags or ["discord", "funny", "simulation", "shorts"],
                "categoryId": "23"  # 23 is Comedy category ID
            },
            "status": {
                "privacyStatus": self.privacy_status,
                "selfDeclaredMadeForKids": self.made_for_kids
            }
        }

        # 1MB chunk sizes for upload tracking
        media = MediaFileUpload(video_path, chunksize=1024*1024, resumable=True)
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        print(f"Starting upload for: {video_path}")
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Uploaded {int(status.progress() * 100)}%...")

        video_id = response.get("id")
        print(f"Upload complete! Video ID: {video_id}")
        print(f"Watch URL: https://www.youtube.com/watch?v={video_id}")
        return video_id

if __name__ == "__main__":
    print("Testing YouTubeUploader initialization and copy flow...")
    try:
        uploader = YouTubeUploader()
        print(f"Credentials initialized at: {uploader.credentials_file}")
        print(f"Secrets file initialized at: {uploader.client_secrets_file}")
    except Exception as e:
        print(f"Initialization check finished with exception: {e}")
