"""Analysis API routes for messages, URLs, emails, screenshots, audio, and phone numbers."""

import io
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.config import Settings
from app.deps import get_app_settings, get_database, get_engine, get_optional_verified_user
from app.models.database import Database
from app.schemas.analysis import (
    AnalysisResponse,
    EmailAnalyzeRequest,
    MessageAnalyzeRequest,
    PhoneAnalyzeRequest,
    UrlAnalyzeRequest,
)
from app.services.gemini_service import CentralAnalysisEngine
from app.services.phone_analyzer import analyze_phone_number

router = APIRouter(prefix="/api/analyze", tags=["Analysis"])

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp"}
ALLOWED_AUDIO_TYPES = {
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/mp4",
    "audio/m4a",
    "audio/x-m4a",
    "audio/ogg",
    "audio/webm",
}


@router.post("/message", response_model=AnalysisResponse)
def analyze_message(
    payload: MessageAnalyzeRequest,
    engine: CentralAnalysisEngine = Depends(get_engine),
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Analyze SMS, WhatsApp, or pasted call transcript for scam tactics."""
    result = engine.analyze_message(
        text=payload.text,
        source=payload.source,
        sender_number=payload.sender_number,
        claimed_organization=payload.claimed_organization,
    )
    saved = db.save_scan(
        current_user["user_id"] if current_user else "",
        "message",
        payload.text,
        result.model_dump(),
    )
    return AnalysisResponse(**saved)


@router.post("/url", response_model=AnalysisResponse)
def analyze_url(
    payload: UrlAnalyzeRequest,
    engine: CentralAnalysisEngine = Depends(get_engine),
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Inspect a URL statically for phishing and brand impersonation without visiting it."""
    result = engine.analyze_url(url=payload.url, context=payload.context)
    saved = db.save_scan(current_user["user_id"] if current_user else "", "url", payload.url, result.model_dump())
    return AnalysisResponse(**saved)


@router.post("/email", response_model=AnalysisResponse)
def analyze_email(
    payload: EmailAnalyzeRequest,
    engine: CentralAnalysisEngine = Depends(get_engine),
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Analyze pasted email content for phishing, fake invoices, and impersonation."""
    result = engine.analyze_email(
        subject=payload.subject or "",
        sender_email=payload.sender_email or "",
        body=payload.body,
        has_attachments=payload.has_attachments,
        attachment_names=payload.attachment_names,
    )
    preview = f"{payload.subject or '(No subject)'} - {payload.body[:100]}"
    saved = db.save_scan(current_user["user_id"] if current_user else "", "email", preview, result.model_dump())
    return AnalysisResponse(**saved)


@router.post("/image", response_model=AnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
    context: str = Form(default=""),
    engine: CentralAnalysisEngine = Depends(get_engine),
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Analyze an uploaded screenshot (PNG/JPEG/WEBP) via Gemini Vision."""
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image type '{content_type}'. Allowed types: PNG, JPEG, WEBP.",
        )

    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds maximum allowed size of {settings.max_upload_mb} MB.",
        )

    try:
        with Image.open(io.BytesIO(raw)) as img:
            img.verify()
    except (UnidentifiedImageError, Exception):
        raise HTTPException(status_code=400, detail="Invalid or corrupted image file.")

    try:
        result = engine.analyze_image(
            image_bytes=raw,
            mime_type="image/jpeg" if content_type == "image/jpg" else content_type,
            filename=file.filename or "screenshot",
            context=context,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    saved = db.save_scan(current_user["user_id"] if current_user else "", "image", f"Screenshot: {file.filename or 'upload'}", result.model_dump())
    return AnalysisResponse(**saved)


@router.post("/audio", response_model=AnalysisResponse)
async def analyze_audio(
    file: Optional[UploadFile] = File(default=None),
    transcript: Optional[str] = Form(default=None),
    context: str = Form(default=""),
    engine: CentralAnalysisEngine = Depends(get_engine),
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Analyze an uploaded audio clip and/or transcript for voice scam indicators."""
    cleaned_transcript = (transcript or "").strip() or None
    audio_bytes: Optional[bytes] = None
    mime_type: Optional[str] = None
    filename: Optional[str] = None

    if file is not None and file.filename:
        content_type = (file.content_type or "").lower()
        if content_type and content_type not in ALLOWED_AUDIO_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported audio type '{content_type}'. Allowed: WAV, MP3, M4A, OGG, WEBM.",
            )
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")
        if len(audio_bytes) > settings.max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Audio file exceeds maximum allowed size of {settings.max_upload_mb} MB.",
            )
        mime_type = content_type or "audio/mpeg"
        filename = file.filename

    if not audio_bytes and not cleaned_transcript:
        raise HTTPException(
            status_code=400,
            detail="Please provide an audio file, a call transcript, or both.",
        )

    try:
        result = engine.analyze_audio(
            audio_bytes=audio_bytes,
            mime_type=mime_type,
            filename=filename,
            transcript=cleaned_transcript,
            context=context,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    preview = filename or (cleaned_transcript or "")[:120]
    saved = db.save_scan(current_user["user_id"] if current_user else "", "audio", f"Audio: {preview}", result.model_dump())
    return AnalysisResponse(**saved)


@router.post("/phone", response_model=AnalysisResponse)
def analyze_phone(
    payload: PhoneAnalyzeRequest,
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> AnalysisResponse:
    """Assess phone number identity and scam risk using verified directory & local reports."""
    result = analyze_phone_number(payload, db)
    saved = db.save_scan(current_user["user_id"] if current_user else "", "phone", f"Phone: {payload.phone_number}", result.model_dump())
    return AnalysisResponse(**saved)
