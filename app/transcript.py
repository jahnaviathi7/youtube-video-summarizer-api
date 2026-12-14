
import re

from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import IpBlocked


# --------------------------------------------------
# CLEAN TRANSCRIPT
# --------------------------------------------------

def clean_transcript(transcript: str) -> str:
    """Remove timestamps, sound captions and extra spaces."""

    if not transcript:
        return ""

    # Remove timestamps such as 00:01 or 01:02:30
    transcript = re.sub(
        r"\b(?:\d{1,2}:)?\d{1,2}:\d{2}\b",
        " ",
        transcript
    )

    # Remove common sound captions
    transcript = re.sub(
        r"\[(?:music|applause|laughter|เสียงเพลง|संगीत)\]",
        " ",
        transcript,
        flags=re.IGNORECASE
    )

    # Remove extra whitespace
    transcript = re.sub(
        r"\s+",
        " ",
        transcript
    )

    return transcript.strip()


# --------------------------------------------------
# EXTRACT YOUTUBE VIDEO ID
# --------------------------------------------------

def get_video_id(url: str):
    """Extract and validate YouTube video ID."""

    if not url or not isinstance(url, str):
        raise ValueError("Please provide a valid YouTube URL")

    url = url.strip()

    if "://" not in url:
        url = "https://" + url

    parsed_url = urlparse(url)
    hostname = (parsed_url.hostname or "").lower()

    video_id = None

    if hostname in ["youtu.be", "www.youtu.be"]:

        parts = parsed_url.path.strip("/").split("/")
        video_id = parts[0] if parts else None

    elif hostname in [
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtube-nocookie.com",
        "www.youtube-nocookie.com"
    ]:

        if parsed_url.path == "/watch":

            video_id = parse_qs(
                parsed_url.query
            ).get("v", [None])[0]

        elif parsed_url.path.startswith(("/embed/", "/shorts/")):

            parts = parsed_url.path.strip("/").split("/")
            video_id = parts[1] if len(parts) > 1 else None

    if not video_id or not re.fullmatch(
        r"[A-Za-z0-9_-]{11}", video_id
    ):
        raise ValueError("Invalid YouTube video ID")

    return video_id


# --------------------------------------------------
# EXTRACT TRANSCRIPT DATA
# --------------------------------------------------

def extract_transcript_data(url: str):
    """Extract transcript and identify caption language."""

    video_id = get_video_id(url)

    try:

        api = YouTubeTranscriptApi()

        transcript = api.fetch(
            video_id,
            languages=["en", "te", "kn", "hi"]
        )

        transcript_text = " ".join(
            snippet.text for snippet in transcript.snippets
        )

        # Clean extracted transcript
        transcript_text = clean_transcript(transcript_text)

        if not transcript_text:
            raise RuntimeError("Transcript is empty")

        return {
            "transcript": transcript_text,
            "language_code": transcript.language_code
        }

    except IpBlocked:

        raise RuntimeError(
            "YouTube is blocking automatic transcript requests "
            "from your network. Please copy the transcript from "
            "YouTube and paste it into the Manual Transcript box."
        )

    except RuntimeError:
        raise

    except Exception as error:

        raise RuntimeError(
            f"Could not extract transcript: {error}"
        )


# --------------------------------------------------
# EXTRACT TRANSCRIPT TEXT ONLY
# --------------------------------------------------

def extract_transcript(url: str):
    """Return transcript text only."""

    return extract_transcript_data(url)["transcript"]
