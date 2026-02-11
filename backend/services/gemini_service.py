import os
import json
import google.generativeai as genai
from schemas.profile_models import AgentReasoning
from schemas.api_models import AnalysisResponse
from utils.prompts import (
    COUNSELOR_SYSTEM_PROMPT,
    ANALYSIS_SYSTEM_PROMPT,
    EXPLORE_SYSTEM_PROMPT,
    PROFILE_EXTRACTION_PROMPT,
    SOP_GENERATION_PROMPT,
    PDF_REPORT_GENERATION_PROMPT
)
from dotenv import load_dotenv

load_dotenv()


class GeminiService:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is not set in environment")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash-lite")

    async def generate_counselor_response(
        self, history: list, current_state: dict
    ) -> AgentReasoning:
        chat = self.model.start_chat(history=[])

        context_prompt = f"""
        {COUNSELOR_SYSTEM_PROMPT}
        
        CURRENT CONVERSATION STATE:
        {json.dumps(current_state)}
        
        CHAT HISTORY:
        {json.dumps(history)}
        
        Based on the user's last message, update the state and generate the next response.
        """

        response = chat.send_message(
            context_prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        try:
            data = json.loads(response.text)
            return AgentReasoning(**data)
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            return AgentReasoning(
                updated_state=current_state,
                internal_thought="Error parsing, defaulting to continue",
                reply_to_user="Could you tell me a bit more about that?",
                profile_update_required=False,
            )

    async def extract_profile_patch(
        self, history: list, existing_profile: dict
    ) -> dict:
        """
        Extracts NEW profile information AND career suggestions from recent turns.
        """
        recent_history = history[-6:] if len(history) > 6 else history

        prompt = f"""
        {PROFILE_EXTRACTION_PROMPT}
        
        EXISTING PROFILE (do NOT repeat unless correcting. UPDATE career scores if new info changes them):
        {json.dumps(existing_profile)}
        
        RECENT CONVERSATION:
        {json.dumps(recent_history)}
        
        Extract new information AND provide updated career_suggestions with match_scores.
        Consider the FULL existing profile + new signals when scoring careers.
        """

        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        try:
            patch = json.loads(response.text)
            return patch
        except Exception as e:
            print(f"Error parsing profile extraction: {e}")
            return {}

    async def analyze_transcript(self, transcript: list) -> AnalysisResponse:
        prompt = f"""
        {ANALYSIS_SYSTEM_PROMPT}
        
        TRANSCRIPT:
        {json.dumps(transcript)}
        """

        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        return AnalysisResponse(**json.loads(response.text))

    async def explore_career(self, career: str, search_context: str) -> dict:
        prompt = f"""
        {EXPLORE_SYSTEM_PROMPT}
        
        TARGET CAREER: {career}
        WEB CONTEXT: {search_context}
        
        Return JSON with fields: preparation_guide, resources (list), current_trends.
        """

        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )
        return json.loads(response.text)
    
    async def generate_sop(self, profile: dict) -> str:
        """Generates a Statement of Purpose based on the student's profile."""
        prompt = SOP_GENERATION_PROMPT.format(profile_json=json.dumps(profile, indent=2))

        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        try:
            data = json.loads(response.text)
            return data.get("sop_text", "Could not generate the essay. Please try again.")
        except Exception as e:
            print(f"Error parsing SOP generation response: {e}")
            # Fallback if JSON parsing fails but there's content
            if response.text:
                return response.text
            return "An error occurred while generating the essay."
        
    async def generate_pdf_content(self, profile: dict, history: list) -> dict:
        """Generates structured JSON content for the entire PDF report."""
        prompt = PDF_REPORT_GENERATION_PROMPT.format(
            profile_json=json.dumps(profile, indent=2),
            history_json=json.dumps(history, indent=2)
        )

        response = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        try:
            # Clean the response text to ensure it's valid JSON
            # The model sometimes wraps the JSON in ```json ... ```
            clean_response = response.text.strip().replace("```json", "").replace("```", "")
            return json.loads(clean_response)
        except (json.JSONDecodeError, Exception) as e:
            print(f"Error parsing PDF content from LLM: {e}")
            return {"error": "Failed to generate report content."}
        
