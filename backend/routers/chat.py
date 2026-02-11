from fastapi import APIRouter, HTTPException
from schemas.api_models import (
    StartChatResponse,
    ChatRequest,
    ChatResponse,
    AnalysisResponse,
    ProfileResponse,
)
from schemas.profile_models import LiveProfileData, CareerSuggestion
from services.conversation_store import ConversationStore
from services.gemini_service import GeminiService

router = APIRouter(prefix="/api/chat", tags=["Chat"])

store = ConversationStore()
ai_service = GeminiService()


@router.post("/start", response_model=StartChatResponse)
async def start_chat():
    conv_id = store.create_session()

    greeting = (
        "Hi there! I'm your career guide. I'm here to help you discover paths "
        "that fit your strengths. To start, what's your name and what grade are you in?"
    )

    store.add_message(conv_id, "model", greeting)
    return StartChatResponse(conversation_id=conv_id, message=greeting)


@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    session = store.get_session(request.conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # 1. Store User Message
    store.add_message(request.conversation_id, "user", request.user_message)

    # 2. Get AI Reasoning & Response
    agent_output = await ai_service.generate_counselor_response(
        history=session["history"], current_state=session["state"]
    )

    # 3. Update Conversation State
    store.update_state(request.conversation_id, agent_output.updated_state.dict())
    store.add_message(request.conversation_id, "model", agent_output.reply_to_user)

    # 4. Determine Status
    status = (
        "ready_for_analysis"
        if agent_output.updated_state.is_sufficient
        else "active"
    )

    return ChatResponse(
        reply=agent_output.reply_to_user,
        status=status,
        profile_update_required=agent_output.profile_update_required,
    )


@router.post("/profile/update", response_model=ProfileResponse)
async def update_profile(request: ChatRequest):
    """
    Called by frontend when profile_update_required=true.
    Extracts new profile data + career suggestions and merges them.
    """
    session = store.get_session(request.conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    existing_profile = store.get_profile(request.conversation_id)

    # Extract new signals + career suggestions
    profile_patch = await ai_service.extract_profile_patch(
        history=session["history"], existing_profile=existing_profile
    )

    # Merge into stored profile
    store.update_profile(request.conversation_id, profile_patch)

    # Return updated profile with top careers
    updated_profile = store.get_profile(request.conversation_id)
    completeness = store.get_profile_completeness(request.conversation_id)
    top_careers = store.get_top_career_suggestions(request.conversation_id, limit=5)

    # Convert career dicts to CareerSuggestion models
    career_models = []
    for c in top_careers:
        try:
            career_models.append(CareerSuggestion(**c))
        except Exception:
            pass

    return ProfileResponse(
        conversation_id=request.conversation_id,
        profile=LiveProfileData(**updated_profile),
        completeness_pct=completeness,
        top_career_paths=career_models,
    )


@router.get("/profile/{conversation_id}", response_model=ProfileResponse)
async def get_profile(conversation_id: str):
    """Read-only: fetch current profile without triggering extraction."""
    session = store.get_session(conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    profile = store.get_profile(conversation_id)
    completeness = store.get_profile_completeness(conversation_id)
    top_careers = store.get_top_career_suggestions(conversation_id, limit=5)

    career_models = []
    for c in top_careers:
        try:
            career_models.append(CareerSuggestion(**c))
        except Exception:
            pass

    return ProfileResponse(
        conversation_id=conversation_id,
        profile=LiveProfileData(**profile),
        completeness_pct=completeness,
        top_career_paths=career_models,
    )


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_chat(request: ChatRequest):
    session = store.get_session(request.conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    transcript = store.get_transcript_text(request.conversation_id)
    analysis = await ai_service.analyze_transcript(transcript)

    return analysis