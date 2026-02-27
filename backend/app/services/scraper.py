import asyncio
import random
import logging
from datetime import datetime
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from fake_useragent import UserAgent

from app.models.domain import Job
from app.services.gemini import gemini_service
from app.services.embeddings import embedding_service

logger = logging.getLogger(__name__)

class JobScraperService:
    def __init__(self):
        self.ua = UserAgent()

    async def _get_page_content(self, url: str) -> str:
        """
        Navigates to a URL using Playwright with a random user agent and delay.
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self.ua.random)
            page = await context.new_page()
            
            # Random delay before request
            await asyncio.sleep(random.uniform(2, 5))
            
            try:
                await page.goto(url, wait_until="networkidle")
                content = await page.content()
                return content
            except Exception as e:
                logger.error(f"Error fetching URL {url}: {str(e)}")
                return ""
            finally:
                await browser.close()

    async def _process_and_store_jobs(self, jobs_data: List[Dict[str, Any]]):
        """
        Processes raw job data: extracts skills via AI, generates embeddings, and saves to DB.
        """
        for data in jobs_data:
            # Prevent duplicates by checking title and company
            existing = await Job.find_one(
                Job.title == data["title"],
                Job.company == data["company"]
            )
            if existing:
                continue

            # Extract structured skills using Gemini
            try:
                ai_analysis = await gemini_service.extract_job_skills(data["description"])
                skills = ai_analysis.get("Required Technical Skills", []) + ai_analysis.get("Soft Skills", [])
            except:
                skills = []

            # Generate embedding for semantic search
            full_text = f"{data['title']} {data['description']}"
            embeddings = embedding_service.generate_embedding(full_text)

            # Store in DB
            job = Job(
                title=data["title"],
                company=data["company"],
                location=data["location"],
                description=data["description"],
                salary=data.get("salary"),
                apply_link=data.get("apply_link"),
                skills=skills,
                embeddings=embeddings,
                posted_at=data.get("posted_at", datetime.utcnow())
            )
            await job.insert()

    async def scrape_indeed(self, keyword: str, location: str):
        """
        Scraper for Indeed.
        """
        # Indeed URL prefix for detail pages often requires a 'jk' param
        url = f"https://www.indeed.com/jobs?q={keyword}&l={location}"
        content = await self._get_page_content(url)
        if not content:
            return

        soup = BeautifulSoup(content, 'html.parser')
        jobs_list = []
        
        cards = soup.select('.job_seen_beacon')
        for card in cards:
            title_elem = card.select_one('h2.jobTitle span')
            company_elem = card.select_one('[data-testid="company-name"]')
            loc_elem = card.select_one('[data-testid="text-location"]')
            snippet_elem = card.select_one('.job-snippet')
            salary_elem = card.select_one('.salary-snippet-container') or card.select_one('.estimated-salary')
            
            # Extract job key for a real apply link if possible
            # Usually found in the h2 a href
            link_elem = card.select_one('h2.jobTitle a')
            job_key = ""
            if link_elem:
                href = link_elem.get('href', '')
                if 'jk=' in href:
                    job_key = href.split('jk=')[1].split('&')[0]
            
            apply_link = f"https://www.indeed.com/viewjob?jk={job_key}" if job_key else url

            if title_elem and company_elem:
                jobs_list.append({
                    "title": title_elem.get_text(strip=True),
                    "company": company_elem.get_text(strip=True),
                    "location": loc_elem.get_text(strip=True) if loc_elem else "Remote",
                    "description": snippet_elem.get_text(strip=True) if snippet_elem else "",
                    "salary": salary_elem.get_text(strip=True) if salary_elem else "Not Disclosed",
                    "apply_link": apply_link,
                    "posted_at": datetime.utcnow()
                })
        
        await self._process_and_store_jobs(jobs_list)

    async def scrape_linkedin(self, keyword: str, location: str):
        """
        Scraper for LinkedIn.
        """
        url = f"https://www.linkedin.com/jobs/search?keywords={keyword}&location={location}"
        content = await self._get_page_content(url)
        if not content:
            return

        soup = BeautifulSoup(content, 'html.parser')
        jobs_list = []
        
        cards = soup.select('.base-search-card')
        for card in cards:
            title_elem = card.select_one('.base-search-card__title')
            company_elem = card.select_one('.base-search-card__subtitle')
            loc_elem = card.select_one('.job-search-card__location')
            link_elem = card.select_one('.base-card__full-link')
            
            apply_link = link_elem.get('href', '').split('?')[0] if link_elem else url

            if title_elem and company_elem:
                jobs_list.append({
                    "title": title_elem.get_text(strip=True),
                    "company": company_elem.get_text(strip=True),
                    "location": loc_elem.get_text(strip=True) if loc_elem else "Remote",
                    "description": title_elem.get_text(strip=True), 
                    "salary": "Not Disclosed",
                    "apply_link": apply_link,
                    "posted_at": datetime.utcnow()
                })
        
        await self._process_and_store_jobs(jobs_list)

job_scraper_service = JobScraperService()
