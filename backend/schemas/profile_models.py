from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class ConversationState(BaseModel):
    covered_dimensions: Dict[str, bool] = Field(
        default={
            "interests": False,
            "subjects": False,
            "strengths": False,
            "work_style": False,
            "personality": False,
        }
    )
    confidence_levels: Dict[str, float] = Field(
        default={
            "interests": 0.0,
            "strengths": 0.0,
            "work_style": 0.0,
        }
    )
    next_conversational_goal: str = "introduction"
    is_sufficient: bool = False


class AgentReasoning(BaseModel):
    """Hidden output from the LLM to manage state"""
    updated_state: ConversationState
    internal_thought: str
    reply_to_user: str
    profile_update_required: bool = False


class CareerSuggestion(BaseModel):
    """A single career path suggestion that evolves with conversation"""
    career_path: str
    match_score: float = 0.0          # 0.0 - 1.0, evolves as more info comes in
    supporting_signals: List[str] = []  # why this career fits
    confidence: str = "low"            # "low", "medium", "high"
    first_suggested_at_turn: int = 0
    last_updated_at_turn: int = 0


class LiveProfileData(BaseModel):
    """
    Incrementally built candidate profile.
    Every field is optional because it gets filled over time.
    """
    # Demographics
    name: Optional[str] = None
    age: Optional[int] = None
    grade: Optional[str] = None
    location: Optional[str] = None

    # Discovered traits
    interests: List[str] = []
    hobbies: List[str] = []
    preferred_subjects: List[str] = []
    disliked_subjects: List[str] = []

    # Inferred dimensions
    strengths: List[str] = []
    weaknesses: List[str] = []
    personality_traits: List[str] = []
    work_style_preferences: List[str] = []
    learning_style: Optional[str] = None

    # Career signals
    dream_jobs_mentioned: List[str] = []
    role_models: List[str] = []
    values: List[str] = []

    # ── NEW: AI-suggested career paths ──
    career_suggestions: List[CareerSuggestion] = []

    # Meta
    raw_signals: List[str] = []
    last_updated_turn: int = 0