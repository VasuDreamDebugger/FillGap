import json
import logging
import asyncio
from typing import Dict, Any, Optional
import google.generativeai as genai
from app.core.config import settings
from app.core.exceptions import BaseCustomException

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def _generate_content_with_retry(self, prompt: str, retries: int = 2) -> Dict[str, Any]:
        """
        Generates content from Gemini with retry logic and strict JSON validation.
        """
        for attempt in range(retries + 1):
            try:
                # Using a prompt suffix to enforce JSON format
                enriched_prompt = f"{prompt}\n\nReturn the response strictly as valid JSON without markdown formatting or code blocks."
                
                response = await asyncio.to_thread(self.model.generate_content, enriched_prompt)
                
                content = response.text.strip()
                
                # Basic cleaning in case model includes markdown markers despite instructions
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()

                try:
                    data = json.loads(content)
                    return data
                except json.JSONDecodeError as e:
                    logger.warning(f"Attempt {attempt + 1}: Failed to decode JSON from Gemini. Content: {content[:100]}...")
                    if attempt == retries:
                        raise BaseCustomException(
                            status_code=500, 
                            detail=f"Invalid JSON response from AI service after {retries} retries."
                        )
            except Exception as e:
                logger.error(f"Attempt {attempt + 1}: Gemini API error: {str(e)}")
                if attempt == retries:
                    raise BaseCustomException(
                        status_code=500, 
                        detail=f"AI service error: {str(e)}"
                    )
                await asyncio.sleep(1)  # Brief wait before retry

    async def extract_resume_structure(self, text: str) -> Dict[str, Any]:
        """
        Parses raw resume text into a structured JSON format.
        """
        prompt = f"""
        Extract the following information from this resume text:
        - Full Name
        - Contact Info (Email, Phone, LinkedIn)
        - Experience (Title, Company, Date Range, Descriptions)
        - Education (Degree, Institution, Year)
        - Skills (Technical, Soft)
        - Summary/Objective
        - Predicted Roles (A list of 3-5 job titles the candidate is suitable for)

        Resume Text:
        {text}
        """
        return await self._generate_content_with_retry(prompt)

    async def extract_job_skills(self, text: str) -> Dict[str, Any]:
        """
        Extracts required and preferred skills from a job description.
        """
        prompt = f"""
        Analyze this job description and extract:
        - Job Title
        - Required Technical Skills
        - Preferred Technical Skills
        - Soft Skills
        - Years of Experience Required
        - Primary Responsibilities

        Job Description:
        {text}
        """
        return await self._generate_content_with_retry(prompt)

    async def optimize_resume(self, resume_json: Dict[str, Any], job_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recommends optimizations for a resume based on a job description.
        """
        prompt = f"""
        Compare this structured resume and job description.
        Provide:
        - Skill Gaps (Skills in job but not in resume)
        - Optimized Summary (Tailored for the job)
        - Keyword Suggestions (To improve ATS score)
        - Specific Bullet Point Improvements for Experience section

        Resume JSON:
        {json.dumps(resume_json)}

        Job JSON:
        {json.dumps(job_json)}
        """
        return await self._generate_content_with_retry(prompt)

gemini_service = GeminiService()
