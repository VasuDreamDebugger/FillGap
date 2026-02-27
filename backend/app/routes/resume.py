from fastapi import APIRouter, Depends, UploadFile, File, status
from app.core.deps import get_current_user
from app.models.domain import User, Resume, Skill
from app.utils.parsers import get_parsed_text
from app.services.nlp import resume_nlp_service
from app.services.gemini import gemini_service
from app.services.embeddings import embedding_service
from app.core.exceptions import BaseCustomException

router = APIRouter()

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    # 1. Read and Validate File
    try:
        file_content = await file.read()
        raw_text = await get_parsed_text(file_content, file.filename)
    except Exception as e:
        raise BaseCustomException(status_code=400, detail=str(e))

    # 2. Extract Skills from DB for NLP matching (Optional/Empty for now)
    # In a full system, we'd fetch all skill names from the Skill collection
    skills_in_db = await Skill.find_all().to_list()
    skill_names = {s.name for s in skills_in_db}

    # 3. NLP Analysis (Deterministic)
    nlp_results = await resume_nlp_service.analyze_resume(raw_text, skill_names)

    # 4. AI Structured Extraction (Gemini)
    ai_results = await gemini_service.extract_resume_structure(raw_text)

    # 5. Generate Embedding of the raw text
    embedding = embedding_service.generate_embedding(raw_text)

    # 6. Store in MongoDB
    resume = Resume(
        user_id=str(current_user.id),
        raw_text=raw_text,
        nlp_data=nlp_results,
        structured_ai_data=ai_results,
        embeddings=embedding
    )
    await resume.insert()

    # 7. Merge and Normalize Skills
    # Combine skills from NLP and AI for a comprehensive list
    raw_skills = list(set(nlp_results.get("skills", []) + ai_results.get("Skills", {}).get("Technical", []) + ai_results.get("Skills", {}).get("Soft", [])))
    
    from app.services.normalization import skill_normalization_service
    normalized_skills_data = await skill_normalization_service.normalize_skills(raw_skills)
    canonical_skills = [s["name"] for s in normalized_skills_data]

    return {
        "success": True,
        "data": {
            "resume_id": str(resume.id),
            "skills": canonical_skills,
            "normalized_skills": normalized_skills_data,
            "summary": ai_results.get("Summary/Objective", ""),
            "predicted_roles": ai_results.get("Predicted Roles", [])
        }
    }


@router.post("/predict", status_code=status.HTTP_200_OK)
async def predict_resume_roles(
    resume_id: str,
    current_user: User = Depends(get_current_user)
):
    from beanie import PydanticObjectId
    from app.services.roles import role_prediction_service
    
    resume = await Resume.get(PydanticObjectId(resume_id))
    if not resume or resume.user_id != str(current_user.id):
        raise BaseCustomException(status_code=404, detail="Resume not found")
    
    if not resume.embeddings:
        raise BaseCustomException(status_code=400, detail="Resume embeddings not generated yet")
        
    predictions = role_prediction_service.predict_roles(resume.embeddings)
    
    return {
        "success": True,
        "data": predictions
    }

@router.get("/{resume_id}/matches", status_code=status.HTTP_200_OK)
async def get_job_matches(
    resume_id: str,
    current_user: User = Depends(get_current_user)
):
    from beanie import PydanticObjectId
    from app.services.matching import job_matching_service
    
    resume = await Resume.get(PydanticObjectId(resume_id))
    if not resume or resume.user_id != str(current_user.id):
        raise BaseCustomException(status_code=404, detail="Resume not found")
        
    matches = await job_matching_service.match_jobs(resume.embeddings, resume.nlp_data.get("skills", []))
    
    return {
        "success": True,
        "data": matches
    }

@router.post("/{resume_id}/optimize/{job_id}", status_code=status.HTTP_200_OK)
async def optimize_resume_for_job(
    resume_id: str,
    job_id: str,
    current_user: User = Depends(get_current_user)
):
    from beanie import PydanticObjectId
    from app.services.gemini import gemini_service
    
    resume = await Resume.get(PydanticObjectId(resume_id))
    job = await Job.get(PydanticObjectId(job_id))
    
    if not resume or resume.user_id != str(current_user.id):
        raise BaseCustomException(status_code=404, detail="Resume not found")
    if not job:
        raise BaseCustomException(status_code=404, detail="Job not found")
        
    optimization = await gemini_service.optimize_resume(resume.structured_ai_data, {
        "title": job.title,
        "description": job.description,
        "skills": job.skills
    })
    
    return {
        "success": True,
        "data": optimization
    }


