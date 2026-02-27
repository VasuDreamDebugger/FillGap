import logging
from typing import List, Dict, Any, Optional
from app.models.domain import Skill
from app.services.embeddings import embedding_service
from app.services.gemini import gemini_service

logger = logging.getLogger(__name__)

class SkillNormalizationService:
    async def normalize_skill(self, raw_skill: str) -> Dict[str, Any]:
        """
        Normalizes a single skill string to a canonical skill in the database.
        Returns a dictionary with canonical name and category.
        """
        # 1. Try Exact Match (Name or Synonyms)
        canonical_skill = await Skill.find_one({
            "$or": [
                {"name": {"$regex": f"^{raw_skill}$", "$options": "i"}},
                {"synonyms": {"$regex": f"^{raw_skill}$", "$options": "i"}}
            ]
        })
        
        if canonical_skill:
            return {
                "name": canonical_skill.name,
                "category": canonical_skill.category,
                "normalized": True,
                "confidence": 1.0
            }

        # 2. Try Semantic Similarity
        # Fetch all skills (In production, consider caching or narrowing down)
        all_skills = await Skill.find_all().to_list()
        if all_skills:
            raw_embedding = embedding_service.generate_embedding(raw_skill)
            
            best_match = None
            max_sim = 0.0
            
            for skill in all_skills:
                # We should have embeddings stored in Skill model ideally, 
                # but for now we generate on the fly or use simple overlap if not available.
                # Let's assume for this MVP we compare names semantically.
                skill_name_embedding = embedding_service.generate_embedding(skill.name)
                sim = embedding_service.cosine_similarity(raw_embedding, skill_name_embedding)
                
                if sim > max_sim:
                    max_sim = sim
                    best_match = skill
            
            if best_match and max_sim > 0.85: # Threshold for semantic match
                return {
                    "name": best_match.name,
                    "category": best_match.category,
                    "normalized": True,
                    "confidence": round(max_sim, 2)
                }

        # 3. AI Fallback (Gemini)
        try:
            prompt = f"Normalize the skill '{raw_skill}'. Provide the canonical name and a category (e.g., Frontend, Backend, ML, DevOps, etc.)."
            ai_data = await gemini_service._generate_content_with_retry(prompt)
            return {
                "name": ai_data.get("name", raw_skill),
                "category": ai_data.get("category", "General"),
                "normalized": True,
                "confidence": 0.5
            }
        except Exception as e:
            logger.error(f"AI Normalization failed for {raw_skill}: {e}")
            return {
                "name": raw_skill,
                "category": "Unknown",
                "normalized": False,
                "confidence": 0.0
            }

    async def normalize_skills(self, raw_skills: List[str]) -> List[Dict[str, Any]]:
        """
        Normalizes a list of skills.
        """
        normalized_results = []
        for skill in raw_skills:
            norm = await self.normalize_skill(skill)
            normalized_results.append(norm)
        return normalized_results

skill_normalization_service = SkillNormalizationService()
