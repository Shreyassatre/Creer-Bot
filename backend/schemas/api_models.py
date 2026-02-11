from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from schemas.profile_models import LiveProfileData, CareerSuggestion


# Chat Flow
class StartChatResponse(BaseModel):
    conversation_id: str
    message: str


class ChatRequest(BaseModel):
    conversation_id: str
    user_message: str = ""


class ChatResponse(BaseModel):
    reply: str
    status: str  # "active" or "ready_for_analysis"
    profile_update_required: bool


# Profile
class ProfileResponse(BaseModel):
    conversation_id: str
    profile: LiveProfileData
    completeness_pct: int
    top_career_paths: List[CareerSuggestion]  # sorted by match_score desc


# Final Dashboard JSON
class CareerRecommendation(BaseModel):
    career_path: str
    confidence_score: int
    why_this_fits: List[str]
    required_skills: List[str]
    next_steps: List[str]


class StudentProfile(BaseModel):
    name: Optional[str] = ""
    education_level: Optional[str] = ""
    interests: List[str] = []
    hobbies: List[str] = []
    preferred_subjects: List[str] = []


class InferredTraits(BaseModel):
    strengths: List[str] = []
    work_preferences: List[str] = []
    learning_style: Optional[str] = ""


class AnalysisResponse(BaseModel):
    student_profile: StudentProfile
    inferred_traits: InferredTraits
    career_recommendations: List[CareerRecommendation]


# Exploration
class ExploreRequest(BaseModel):
    career_path: str


class ExploreResponse(BaseModel):
    career_path: str
    preparation_guide: str
    resources: List[str]
    current_trends: str

class SopRequest(BaseModel):
    conversation_id: str

class SopResponse(BaseModel):
    sop_text: str

class ReportRequest(BaseModel):
    conversation_id: str
    