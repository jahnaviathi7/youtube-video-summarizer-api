
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json
from urllib.parse import urlencode
from urllib.request import urlopen

from app.transcript import extract_transcript_data, clean_transcript
from app.summarizer import generate_summary


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="YouTube Video Summarization API",
    description="AI-powered YouTube video summarization API",
    version="4.1.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class VideoRequest(BaseModel):
    url: str
    transcript: Optional[str] = None
    language_code: str = "en"


# --------------------------------------------------
# GET YOUTUBE VIDEO DETAILS
# --------------------------------------------------

def get_video_details(video_url: str):
    """Get YouTube title, channel name and thumbnail."""

    try:
        params = urlencode({
            "url": video_url,
            "format": "json"
        })

        api_url = f"https://www.youtube.com/oembed?{params}"

        with urlopen(api_url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        return {
            "title": data.get("title"),
            "channel_name": data.get("author_name"),
            "thumbnail_url": data.get("thumbnail_url")
        }

    except Exception:
        return {
            "title": None,
            "channel_name": None,
            "thumbnail_url": None
        }


# --------------------------------------------------
# GET AND CLEAN TRANSCRIPT
# --------------------------------------------------

def get_transcript_data(request: VideoRequest):
    """Get and clean manual or automatic transcript."""

    if request.transcript is not None:

        transcript = clean_transcript(request.transcript)

        if not transcript:
            raise ValueError("Please paste a transcript.")

        if len(transcript) < 20:
            raise ValueError(
                "Transcript is too short. Please paste the complete transcript."
            )

        supported_languages = ["en", "te", "kn", "hi"]

        if request.language_code not in supported_languages:
            raise ValueError(
                "Unsupported language. Use en, te, kn or hi."
            )

        return {
            "transcript": transcript,
            "language_code": request.language_code,
            "source": "manual"
        }

    # Automatic transcript extraction
    data = extract_transcript_data(request.url)

    transcript = clean_transcript(data["transcript"])

    if not transcript:
        raise ValueError("The extracted transcript is empty.")

    return {
        "transcript": transcript,
        "language_code": data["language_code"],
        "source": "automatic"
    }


# --------------------------------------------------
# HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "project": "YouTube Video Summarization API",
        "version": "4.1.0",
        "status": "Running successfully",
        "summary_language": "English",
        "manual_transcript_support": True,
        "transcript_cleaning": True
    }


# --------------------------------------------------
# ABOUT ENDPOINT
# --------------------------------------------------

@app.get("/about")
def about():

    return {
        "project": "YouTube Video Summarization API",

        "features": [
            "Automatic YouTube transcript extraction",
            "Manual transcript input",
            "Transcript cleaning",
            "Telugu to English translation",
            "Hindi to English translation",
            "Kannada to English translation",
            "English text summarization",
            "Short summary generation",
            "Detailed summary generation",
            "Key points extraction",
            "YouTube video title extraction",
            "Channel name extraction",
            "Video thumbnail extraction",
            "Transcript download",
            "Summary download"
        ]
    }


# --------------------------------------------------
# TRANSCRIPT ENDPOINT
# --------------------------------------------------

@app.post("/transcript")
def get_transcript(request: VideoRequest):

    try:

        data = get_transcript_data(request)

        transcript = data["transcript"]

        return {
            "success": True,
            "video_url": request.url,
            "language": data["language_code"],
            "source": data["source"],
            "transcript": transcript,
            "word_count": len(transcript.split()),
            "character_count": len(transcript)
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# --------------------------------------------------
# DOWNLOAD TRANSCRIPT ENDPOINT
# --------------------------------------------------

@app.post("/download-transcript")
def download_transcript(request: VideoRequest):

    try:

        data = get_transcript_data(request)

        return PlainTextResponse(
            content=data["transcript"],
            media_type="text/plain",
            headers={
                "Content-Disposition":
                'attachment; filename="youtube_transcript.txt"'
            }
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# --------------------------------------------------
# SUMMARIZE VIDEO ENDPOINT
# --------------------------------------------------

@app.post("/summarize")
def summarize_video(request: VideoRequest):

    try:

        # Get cleaned transcript
        data = get_transcript_data(request)

        transcript = data["transcript"]
        language_code = data["language_code"]

        # Get YouTube video details
        video_details = get_video_details(request.url)

        # Generate AI summary
        result = generate_summary(
            transcript,
            language_code
        )

        return {
            "success": True,

            "video_url": request.url,

            "video_details": video_details,

            "transcript_statistics": {
                "original_language": language_code,
                "word_count": len(transcript.split()),
                "character_count": len(transcript),
                "source": data["source"]
            },

            "summary_language": "English",

            "summary": {
                "short_summary": result["short_summary"],
                "detailed_summary": result["detailed_summary"],
                "key_points": result["key_points"]
            }
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Summarization failed: {str(error)}"
        )
