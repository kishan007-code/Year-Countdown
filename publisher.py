
import os
import json
from pathlib import Path

import requests


# ==========================================
# CONFIGURATION
# ==========================================

GRAPH_VERSION = "v27.0"

PAGE_ID = os.getenv("META_PAGE_ID")
ACCESS_TOKEN = os.getenv("META_PAGE_ACCESS_TOKEN")

BASE_DIR = Path(__file__).resolve().parent

VIDEO_PATH = BASE_DIR / "media" / "videos" / "main" / "1920p30" / "YearProgress.mp4"

CAPTION = (
    "Another day has passed. "
    "Make your time count.\n\n"
    "#YearProgress #TimeIsPrecious #DaysLost"
)


# ==========================================
# VALIDATION
# ==========================================

def validate_configuration():

    if not PAGE_ID:
        raise RuntimeError("META_PAGE_ID is missing.")

    if not ACCESS_TOKEN:
        raise RuntimeError("META_PAGE_ACCESS_TOKEN is missing.")

    if not VIDEO_PATH.exists():
        raise FileNotFoundError(
            f"Video not found: {VIDEO_PATH}"
        )


# ==========================================
# FACEBOOK REEL PUBLISHER
# ==========================================

def publish_facebook_reel():

    validate_configuration()

    graph_url = (
        f"https://graph.facebook.com/"
        f"{GRAPH_VERSION}/{PAGE_ID}/video_reels"
    )

    print("Starting Facebook Reel upload...")

    # STEP 1: CREATE UPLOAD SESSION

    start_response = requests.post(
        graph_url,
        data={
            "upload_phase": "START",
            "access_token": ACCESS_TOKEN
        },
        timeout=60
    )

    if not start_response.ok:
        print("\nMETA API ERROR")
        print("Status:", start_response.status_code)
        print("Response:", start_response.text)

        raise RuntimeError("Facebook upload session creation failed.")

    start_data = start_response.json()

    video_id = start_data["video_id"]
    upload_url = start_data["upload_url"]

    print("Upload session created.")
    print("Video ID:", video_id)

    # STEP 2: UPLOAD VIDEO

    file_size = VIDEO_PATH.stat().st_size

    headers = {
        "Authorization": f"OAuth {ACCESS_TOKEN}",
        "offset": "0",
        "file_size": str(file_size),
        "Content-Type": "application/octet-stream"
    }

    with open(VIDEO_PATH, "rb") as video_file:

        upload_response = requests.post(
            upload_url,
            headers=headers,
            data=video_file,
            timeout=600
        )

    if not upload_response.ok:
        print("UPLOAD ERROR:", upload_response.text)
        raise RuntimeError("Facebook video upload failed.")

    upload_data = upload_response.json()

    if not upload_data.get("success"):
        raise RuntimeError(
            f"Facebook upload failed: {upload_data}"
        )

    print("Video uploaded successfully.")

    # STEP 3: PUBLISH REEL

    finish_response = requests.post(
        graph_url,
        data={
            "upload_phase": "FINISH",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": CAPTION,
            "title": "Year Progress",
            "access_token": ACCESS_TOKEN
        },
        timeout=120
    )

    if not finish_response.ok:
        print("PUBLISH ERROR:", finish_response.text)
        raise RuntimeError("Facebook Reel publishing failed.")

    finish_data = finish_response.json()

    if finish_data.get("success") is not True:
        raise RuntimeError(
            f"Facebook publishing failed: {finish_data}"
        )

    # STEP 4: RECORD PUBLISHING DETAILS

    post_id = finish_data.get("post_id")

    print("\n========== PUBLISHING REPORT ==========")

    print("Publishing successful!")
    print("Page ID:", PAGE_ID)
    print("Video ID:", video_id)
    print("Post ID:", post_id or "Not returned by Meta")

    print("\nMeta FINISH response:")

    print(
        json.dumps(
            finish_data,
            indent=4,
            ensure_ascii=False
        )
    )

    print("=======================================\n")

    return {
        "video_id": video_id,
        "post_id": post_id,
        "response": finish_data
    }


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    publish_facebook_reel()
