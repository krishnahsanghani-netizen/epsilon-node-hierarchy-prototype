from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse


class IngestError(RuntimeError):
    pass


def load_text_file(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        raise IngestError(f"Text input file not found: {p}")
    text = p.read_text(encoding="utf-8")
    if not text.strip():
        raise IngestError("Text input is empty")
    return text


def load_pdf_file(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        raise IngestError(f"PDF input file not found: {p}")

    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise IngestError(
            "PDF support requires optional dependency 'pypdf'. Install with: pip install pypdf"
        ) from exc

    reader = PdfReader(str(p))
    parts: list[str] = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")

    text = "\n".join(parts).strip()
    if not text:
        raise IngestError("No extractable text found in PDF")
    return text


def _extract_video_id(url: str) -> str | None:
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    if "youtube.com" in host:
        query = parse_qs(parsed.query)
        vid = query.get("v", [None])[0]
        return vid
    if "youtu.be" in host:
        path = parsed.path.strip("/")
        return path or None
    return None


def load_youtube_transcript(url: str) -> str:
    video_id = _extract_video_id(url)
    if not video_id:
        raise IngestError("Invalid YouTube URL")

    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise IngestError(
            "YouTube transcript support requires optional dependency 'youtube-transcript-api'. Install with: pip install youtube-transcript-api"
        ) from exc

    try:
        chunks = YouTubeTranscriptApi.get_transcript(video_id)
    except Exception as exc:
        raise IngestError(f"Failed to fetch transcript for video id '{video_id}': {exc}") from exc

    text = " ".join(chunk.get("text", "").strip() for chunk in chunks)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise IngestError("Transcript was empty")
    return text


def ingest(source: str, source_type: str) -> str:
    source_type = source_type.lower().strip()
    if source_type == "text":
        return load_text_file(source)
    if source_type == "pdf":
        return load_pdf_file(source)
    if source_type == "youtube":
        return load_youtube_transcript(source)
    raise IngestError("source_type must be one of: text, pdf, youtube")
