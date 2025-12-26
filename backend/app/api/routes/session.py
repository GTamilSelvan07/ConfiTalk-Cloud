"""
Session API Routes
Session management and AI interactions (STT, TTS, LLM, IELTS evaluation)
"""
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form, status
from fastapi.responses import Response

from app.api.deps import (
    get_current_user, ClerkUser, get_db,
    get_stt, get_tts, get_llm, get_evaluator, get_storage
)
from app.models.schemas import (
    SessionCreate, SessionResponse,
    TranscribeResponse, BrainstormRequest, PhrasesRequest,
    FeedbackRequest, EvaluateRequest, EvaluationResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Create a new practice session.

    Args:
        session_data: Session creation data (topic, ielts_part, etc.)
        user: Current authenticated user

    Returns:
        Created session
    """
    db = get_db()

    try:
        # Get user from database
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        user_id = db_user.data[0]["id"]

        # Create session
        session = db.table("sessions").insert({
            "user_id": user_id,
            "topic": session_data.topic,
            "ielts_part": session_data.ielts_part,
            "class_id": session_data.class_id,
            "lesson_id": session_data.lesson_id,
            "status": "in_progress"
        }).execute()

        logger.info(f"Created session {session.data[0]['id']} for user {user_id}")
        return session.data[0]

    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Get session by ID.
    Users can only access their own sessions (or teachers can access class sessions).
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get session
        session = db.table("sessions").select("*").eq("id", session_id).execute()

        if not session.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

        session_data = session.data[0]

        # Check access
        if session_data["user_id"] != user_id and not user.is_teacher():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        return session_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get session: {str(e)}"
        )


@router.post("/{session_id}/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(
    session_id: str,
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None),
    user: ClerkUser = Depends(get_current_user)
):
    """
    Transcribe audio using Deepgram STT.

    Args:
        session_id: Session ID
        audio: Audio file (any format)
        language: Optional language code
        user: Current user

    Returns:
        Transcription result
    """
    stt = get_stt()

    try:
        # Read audio data
        audio_data = await audio.read()

        # Transcribe
        result = await stt.transcribe(
            audio=audio_data,
            language=language,
            detect_language=(language is None)
        )

        logger.info(f"Transcribed audio for session {session_id}: {len(result['text'])} chars")

        return TranscribeResponse(**result)

    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(e)}"
        )


@router.post("/{session_id}/synthesize")
async def synthesize_speech(
    session_id: str,
    text: str = Form(...),
    voice: Optional[str] = Form(None),
    native_language: Optional[str] = Form(None),
    rate: str = Form("+0%"),
    user: ClerkUser = Depends(get_current_user)
):
    """
    Synthesize speech from text using Azure TTS.
    Supports bilingual synthesis with [EN]/[L1] markers.

    Args:
        session_id: Session ID
        text: Text to synthesize (may contain [EN]/[L1] markers)
        voice: Optional voice name
        native_language: Native language for bilingual synthesis
        rate: Speech rate modifier
        user: Current user

    Returns:
        Audio file (MP3)
    """
    tts = get_tts()

    try:
        # Synthesize
        audio_data = await tts.synthesize(
            text=text,
            voice=voice,
            native_language=native_language,
            rate=rate
        )

        logger.info(f"Synthesized {len(audio_data)} bytes for session {session_id}")

        return Response(
            content=audio_data,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename=speech_{session_id}.mp3"
            }
        )

    except Exception as e:
        logger.error(f"TTS synthesis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"TTS failed: {str(e)}"
        )


@router.post("/{session_id}/brainstorm")
async def brainstorm_ideas(
    session_id: str,
    request: BrainstormRequest,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Get brainstorming help from LLM.

    Args:
        session_id: Session ID
        request: Brainstorm request (topic, thoughts, level, etc.)
        user: Current user

    Returns:
        Brainstorming guidance text
    """
    llm = get_llm()

    try:
        response = await llm.brainstorm(
            topic=request.topic,
            thoughts=request.thoughts,
            level=request.level,
            native_language=request.native_language,
            region=request.region
        )

        logger.info(f"Generated brainstorm for session {session_id}")

        return {"text": response}

    except Exception as e:
        logger.error(f"Brainstorm failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Brainstorm failed: {str(e)}"
        )


@router.post("/{session_id}/phrases")
async def get_useful_phrases(
    session_id: str,
    request: PhrasesRequest,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Get useful phrases for topic.

    Args:
        session_id: Session ID
        request: Phrases request
        user: Current user

    Returns:
        List of useful phrases with explanations
    """
    llm = get_llm()

    try:
        response = await llm.get_phrases(
            topic=request.topic,
            input_text=request.input_text,
            level=request.level,
            native_language=request.native_language,
            region=request.region
        )

        logger.info(f"Generated phrases for session {session_id}")

        return {"text": response}

    except Exception as e:
        logger.error(f"Phrases generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Phrases generation failed: {str(e)}"
        )


@router.post("/{session_id}/feedback")
async def get_feedback(
    session_id: str,
    request: FeedbackRequest,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Get conversational feedback on speaking response.

    Args:
        session_id: Session ID
        request: Feedback request
        user: Current user

    Returns:
        Feedback text
    """
    llm = get_llm()

    try:
        response = await llm.get_feedback(
            response=request.response,
            level=request.level,
            native_language=request.native_language,
            region=request.region
        )

        logger.info(f"Generated feedback for session {session_id}")

        return {"text": response}

    except Exception as e:
        logger.error(f"Feedback generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Feedback generation failed: {str(e)}"
        )


@router.post("/{session_id}/evaluate", response_model=EvaluationResponse)
async def evaluate_ielts(
    session_id: str,
    request: EvaluateRequest,
    user: ClerkUser = Depends(get_current_user)
):
    """
    Evaluate speaking response using IELTS criteria.
    Combines heuristic analysis with LLM-enhanced evaluation.

    Args:
        session_id: Session ID
        request: Evaluation request
        user: Current user

    Returns:
        Complete IELTS evaluation with band scores
    """
    evaluator = get_evaluator(
        native_language=request.native_language,
        level=request.level
    )
    llm = get_llm()
    db = get_db()
    storage = get_storage()

    try:
        # Heuristic analysis
        heuristic_eval = evaluator.analyze_transcript(
            transcript=request.transcript,
            duration_seconds=request.duration_seconds
        )

        # LLM-enhanced evaluation
        try:
            llm_eval = await llm.evaluate_ielts(
                transcript=request.transcript,
                topic=request.topic,
                level=request.level,
                native_language=request.native_language
            )

            # Merge evaluations (prefer LLM for detailed feedback)
            evaluation = EvaluationResponse(
                overall_band=llm_eval.get("overall_band", heuristic_eval.overall_band),
                fluency_coherence=llm_eval.get("fluency_coherence", heuristic_eval.fluency_coherence.__dict__),
                lexical_resource=llm_eval.get("lexical_resource", heuristic_eval.lexical_resource.__dict__),
                grammatical_range_accuracy=llm_eval.get("grammatical_range_accuracy", heuristic_eval.grammatical_range_accuracy.__dict__),
                pronunciation=llm_eval.get("pronunciation", heuristic_eval.pronunciation.__dict__),
                summary=llm_eval.get("summary", heuristic_eval.summary),
                strengths=llm_eval.get("strengths", heuristic_eval.strengths),
                areas_to_improve=llm_eval.get("areas_to_improve", heuristic_eval.areas_to_improve)
            )
        except Exception as llm_error:
            logger.warning(f"LLM evaluation failed, using heuristic only: {llm_error}")
            # Fallback to heuristic evaluation
            evaluation = EvaluationResponse(
                overall_band=heuristic_eval.overall_band,
                fluency_coherence=heuristic_eval.fluency_coherence.__dict__,
                lexical_resource=heuristic_eval.lexical_resource.__dict__,
                grammatical_range_accuracy=heuristic_eval.grammatical_range_accuracy.__dict__,
                pronunciation=heuristic_eval.pronunciation.__dict__,
                summary=heuristic_eval.summary,
                strengths=heuristic_eval.strengths,
                areas_to_improve=heuristic_eval.areas_to_improve
            )

        # Update session with evaluation results
        db.table("sessions").update({
            "status": "completed",
            "transcript": request.transcript,
            "word_count": len(request.transcript.split()),
            "duration_seconds": request.duration_seconds,
            "overall_band": evaluation.overall_band,
            "fluency_band": evaluation.fluency_coherence.band,
            "lexical_band": evaluation.lexical_resource.band,
            "grammar_band": evaluation.grammatical_range_accuracy.band,
            "pronunciation_band": evaluation.pronunciation.band,
            "evaluation_method": "llm_enhanced" if "llm_eval" in locals() else "heuristic"
        }).eq("id", session_id).execute()

        logger.info(f"Completed evaluation for session {session_id}: Band {evaluation.overall_band}")

        return evaluation

    except Exception as e:
        logger.error(f"Evaluation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Evaluation failed: {str(e)}"
        )
