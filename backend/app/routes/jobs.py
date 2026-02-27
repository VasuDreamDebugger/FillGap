from fastapi import APIRouter, Depends, status, BackgroundTasks
from app.core.deps import get_current_user
from app.models.domain import User, Job
from app.services.scraper import job_scraper_service
from pydantic import BaseModel

router = APIRouter()

class ScrapeRequest(BaseModel):
    keyword: str
    location: str = "Remote"

@router.post("/scrape", status_code=status.HTTP_202_ACCEPTED)
async def trigger_job_scrape(
    request: ScrapeRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """
    Triggers an async job scrape for a specific keyword and location.
    """
    background_tasks.add_task(job_scraper_service.scrape_indeed, request.keyword, request.location)
    background_tasks.add_task(job_scraper_service.scrape_linkedin, request.keyword, request.location)
    
    return {
        "success": True,
        "message": f"Scraping started for {request.keyword} in {request.location}."
    }

@router.get("/list", status_code=status.HTTP_200_OK)
async def list_jobs(
    limit: int = 10,
    skip: int = 0
):
    """
    Simple list of all scraped jobs.
    """
    jobs = await Job.find_all().skip(skip).limit(limit).to_list()
    return {
        "success": True,
        "data": jobs
    }
