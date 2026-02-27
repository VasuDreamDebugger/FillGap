from datetime import datetime
from typing import Dict, List, Optional
from beanie import Document, Indexed
from pydantic import EmailStr, Field

class User(Document):
    email: Indexed(EmailStr, unique=True)
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"

class Resume(Document):
    user_id: Indexed(str)
    raw_text: str
    nlp_data: Dict
    structured_ai_data: Dict
    embeddings: Optional[List[float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "resumes"

class Job(Document):
    title: Indexed(str)
    company: str
    location: str
    description: str
    salary: Optional[str] = None
    apply_link: Optional[str] = None
    skills: List[str] = []
    embeddings: Optional[List[float]] = None
    posted_at: Indexed(datetime) = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "jobs"

class Skill(Document):
    name: Indexed(str, unique=True)
    category: str
    parent_skill: Optional[str] = None
    synonyms: List[str] = []

    class Settings:
        name = "skills"
