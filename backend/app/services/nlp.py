import re
import spacy
from typing import List, Dict, Set
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If not found, we assume the user will install it or it will be installed via requirements
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

class ResumeNLPService:
    def __init__(self):
        self.nlp = nlp
        self.stop_words = self.nlp.Defaults.stop_words

    def preprocess_text(self, text: str) -> str:
        """
        Tokenizes, lemmatizes, and removes stop words/punctuation.
        """
        doc = self.nlp(text.lower())
        tokens = [
            token.lemma_ for token in doc 
            if not token.is_stop and not token.is_punct and not token.is_space
        ]
        return " ".join(tokens)

    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """
        Extracts top keywords using TF-IDF.
        """
        preprocessed = self.preprocess_text(text)
        if not preprocessed:
            return []
            
        vectorizer = TfidfVectorizer(max_features=100)
        tfidf_matrix = vectorizer.fit_transform([preprocessed])
        
        feature_names = vectorizer.get_feature_names_out()
        scores = tfidf_matrix.toarray().flatten()
        
        sorted_indices = np.argsort(scores)[::-1]
        return [feature_names[i] for i in sorted_indices[:top_n]]

    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extracts named entities using spaCy NER.
        """
        doc = self.nlp(text)
        entities = []
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_
            })
        return entities

    def extract_skills(self, text: str, skill_db: Set[str]) -> List[str]:
        """
        Matches text against a database of skills using regex for boundary matching.
        """
        found_skills = set()
        text_lower = text.lower()
        
        for skill in skill_db:
            # Use regex to find whole words/phrases to avoid partial matches (e.g., 'C' in 'CAT')
            pattern = rf"\b{re.escape(skill.lower())}\b"
            if re.search(pattern, text_lower):
                found_skills.add(skill)
                
        return list(found_skills)

    async def analyze_resume(self, text: str, skill_db: Set[str] = None) -> Dict:
        """
        Performs full deterministic NLP analysis.
        """
        if skill_db is None:
            skill_db = set() # Fallback for now

        keywords = self.extract_keywords(text)
        entities = self.extract_entities(text)
        skills = self.extract_skills(text, skill_db)
        
        # Simple confidence score calculation based on extraction density
        # In a real scenario, this would be more complex
        confidence_score = 0.0
        if text:
            score_base = (len(skills) * 0.5) + (len(keywords) * 0.2) + (len(entities) * 0.1)
            confidence_score = min(round(score_base / 10, 2), 1.0)

        return {
            "keywords": keywords,
            "entities": entities,
            "skills": skills,
            "confidence_score": confidence_score
        }

resume_nlp_service = ResumeNLPService()
