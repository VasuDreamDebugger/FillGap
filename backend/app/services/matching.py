from typing import List, Dict, Any
from app.models.domain import Job
from app.services.embeddings import embedding_service

class JobMatchingService:
    async def match_jobs(self, resume_embedding: List[float], resume_skills: List[str], top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Matches a resume against all jobs in the database using a hybrid score of:
        - 60% Semantic Similarity (Embeddings)
        - 40% Skill Overlap (Set intersection)
        """
        # Fetch all jobs with embeddings
        # In a high-scale production app, we would use a vector database (like MongoDB Atlas Vector Search)
        # for the similarity part, but for this implementation we perform a linear scan.
        all_jobs = await Job.find(Job.embeddings != None).to_list()
        
        matches = []
        resume_skills_set = set(s.lower() for s in resume_skills)

        for job in all_jobs:
            if not job.embeddings:
                continue

            # 1. Semantic Similarity (60%)
            similarity = embedding_service.cosine_similarity(resume_embedding, job.embeddings)
            
            # 2. Skill Overlap (40%)
            job_skills_set = set(s.lower() for s in job.skills)
            matched_skills = resume_skills_set & job_skills_set
            missing_skills = job_skills_set - resume_skills_set
            
            if job_skills_set:
                skill_overlap_ratio = len(matched_skills) / len(job_skills_set)
            else:
                # If no skills are defined for the job, we treat overlap as neutral/full
                skill_overlap_ratio = 1.0

            # 3. Combined Score
            # Normalize scores to 0-100 range
            match_score = (similarity * 0.6) + (skill_overlap_ratio * 0.4)
            match_score_percentage = int(max(0, match_score) * 100)

            matches.append({
                "job_id": str(job.id),
                "title": job.title,
                "company": job.company,
                "match_score": match_score_percentage,
                "matched_skills": list(matched_skills),
                "missing_skills": list(missing_skills)
            })

        # Sort by match score descending
        matches.sort(key=lambda x: x["match_score"], reverse=True)

        return matches[:top_n]

job_matching_service = JobMatchingService()
