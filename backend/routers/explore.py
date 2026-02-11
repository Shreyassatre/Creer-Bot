# FILE: routers/explore.py

import io
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from schemas.api_models import ExploreRequest, ExploreResponse, ReportRequest, SopRequest, SopResponse
from services.conversation_store import ConversationStore
from services.gemini_service import GeminiService
from services.report_service import ReportService
from services.search_service import SearchService

router = APIRouter(prefix="/api/career", tags=["Career"])

ai_service = GeminiService()
search_service = SearchService()

def format_resources_list(value) -> list:
    """Helper to convert resources (list of dicts or strings) to list of strings."""
    if not isinstance(value, list):
        return []
    
    formatted_list = []
    for item in value:
        if isinstance(item, str):
            formatted_list.append(item)
        elif isinstance(item, dict):
            name = item.get('name') or item.get('title') or item.get('resource')
            url = item.get('link') or item.get('url') or item.get('website')
            desc = item.get('description')
            
            # Smart formatting based on what fields exist
            if name and url:
                formatted_list.append(f"{name}: {url}")
            elif name and desc:
                formatted_list.append(f"{name} - {desc}")
            elif name:
                formatted_list.append(name)
            elif url:
                formatted_list.append(url)
            else:
                formatted_list.append(" ".join(str(v) for v in item.values() if v))
    return formatted_list

def format_preparation_guide(raw_data) -> str:
    """
    Parses complex AI output for preparation guides into clean Markdown.
    """
    if isinstance(raw_data, str):
        return raw_data

    markdown_output = ""

    if isinstance(raw_data, dict):
        # Case: AI returned a single dict instead of a list (rare but happens)
        raw_data = [raw_data]

    if isinstance(raw_data, list):
        for index, item in enumerate(raw_data):
            if isinstance(item, dict):
                # 1. Determine Title
                title = item.get('title') or item.get('step_name')
                
                # If no text title, check if 'step' is a string. If it's just a number, create a generic title.
                if not title:
                    step_val = item.get('step')
                    if isinstance(step_val, str) and len(step_val) > 3:
                        title = step_val
                    else:
                        title = f"Step {index + 1}"

                # 2. Extract Content
                desc = item.get('description') or item.get('details') or item.get('overview')
                sub_steps = item.get('actionable_steps') or item.get('sub_steps') or item.get('items')

                # 3. Build Markdown
                markdown_output += f"### {title}\n"
                
                if desc:
                    markdown_output += f"{desc}\n\n"
                
                if sub_steps and isinstance(sub_steps, list):
                    for s in sub_steps:
                        markdown_output += f"- {s}\n"
                
                markdown_output += "\n" # Spacing
            else:
                # Fallback for simple string items
                markdown_output += f"- {item}\n"

    return markdown_output

def format_trends(raw_data) -> str:
    """Parses trend lists (dicts or strings) into Markdown."""
    if isinstance(raw_data, str):
        return raw_data
        
    markdown_output = ""
    
    if isinstance(raw_data, list):
        for item in raw_data:
            if isinstance(item, dict):
                trend = item.get('trend') or item.get('title')
                desc = item.get('description')
                
                if trend:
                    markdown_output += f"**• {trend}**\n"
                if desc:
                    markdown_output += f"  {desc}\n\n"
            else:
                markdown_output += f"• {item}\n"
                
    return markdown_output

@router.post("/explore", response_model=ExploreResponse)
async def explore_career_path(request: ExploreRequest):
    # 1. Search context
    web_context = search_service.search_career_resources(request.career_path)
    
    # 2. Get AI Data
    raw_data = await ai_service.explore_career(request.career_path, web_context)
    
    # 3. Extract Raw Fields
    raw_guide = raw_data.get("preparation_guide", "")
    raw_resources = raw_data.get("resources", [])
    raw_trends = raw_data.get("current_trends", "")

    # 4. Handle "beginner_resources" if the AI put them inside the guide dict
    extra_resources = []
    if isinstance(raw_guide, dict) and "beginner_resources" in raw_guide:
        extra_resources = raw_guide["beginner_resources"]
        # If the AI put steps inside a key like 'immediate_actionable_steps', extract that list for processing
        if "immediate_actionable_steps" in raw_guide:
            raw_guide = raw_guide["immediate_actionable_steps"]

    # 5. Format Everything
    final_prep_guide = format_preparation_guide(raw_guide)
    final_trends = format_trends(raw_trends)
    
    # Merge and format resources
    all_resources = raw_resources + extra_resources
    final_resources = format_resources_list(all_resources)

    return ExploreResponse(
        career_path=request.career_path,
        preparation_guide=final_prep_guide,
        resources=final_resources,
        current_trends=final_trends
    )

store = ConversationStore()

@router.post("/generate-sop", response_model=SopResponse)
async def generate_sop(request: SopRequest):
    """Generates a Statement of Purpose based on the conversation profile."""
    session = store.get_session(request.conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    profile = session.get("profile")
    if not profile:
        raise HTTPException(status_code=400, detail="Profile is empty. Cannot generate SOP.")

    sop_text = await ai_service.generate_sop(profile)

    return SopResponse(sop_text=sop_text)

report_service = ReportService()

# @router.post("/download-report")
# async def download_report(request: ReportRequest):
#     """Generates and downloads a comprehensive PDF report."""
#     session = store.get_session(request.conversation_id)
#     if not session:
#         raise HTTPException(status_code=404, detail="Conversation not found")

#     profile = session.get("profile")
#     history = session.get("history")

#     try:
#         pdf_bytes = report_service.generate_pdf(profile, history)
        
#         # Create a BytesIO stream
#         buffer = io.BytesIO(pdf_bytes)
        
#         headers = {
#             'Content-Disposition': f'attachment; filename="Career_Report_{profile.get("name", "Student")}.pdf"'
#         }
        
#         return StreamingResponse(buffer, media_type="application/pdf", headers=headers)
#     except Exception as e:
#         print(f"PDF Generation Error: {e}")
#         raise HTTPException(status_code=500, detail=str(e))

@router.post("/download-report")
async def download_report(request: ReportRequest):
    """Generates and downloads a comprehensive PDF report using LLM content."""
    session = store.get_session(request.conversation_id)
    if not session:
        raise HTTPException(status_code=404, detail="Conversation not found")

    profile = session.get("profile")
    history = session.get("history")

    if not profile:
        raise HTTPException(status_code=400, detail="Profile data is missing.")

    try:
        # 1. Generate the report's text content from the LLM
        report_content = await ai_service.generate_pdf_content(profile, history)
        
        if "error" in report_content:
             raise HTTPException(status_code=500, detail=report_content["error"])

        # 2. Build the PDF using the generated content
        pdf_bytes = report_service.generate_pdf(profile, report_content)
        
        buffer = io.BytesIO(pdf_bytes)
        
        student_name = report_content.get("student_name", "Student").replace(" ", "_")
        headers = {
            'Content-Disposition': f'attachment; filename="Career_Report_{student_name}.pdf"'
        }
        
        return StreamingResponse(buffer, media_type="application/pdf", headers=headers)
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred while creating the report.")
