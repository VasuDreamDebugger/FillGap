import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient | None = None

db = Database()

async def connect_to_mongo():
    """Create MongoDB connection."""
    logger.info("Connecting to MongoDB...")
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    # verify connection
    await db.client.admin.command('ping')
    
    # Initialize Beanie ODM
    from beanie import init_beanie
    from app.models.domain import User, Resume, Job, Skill
    await init_beanie(
        database=db.client.get_default_database(),
        document_models=[User, Resume, Job, Skill]
    )
    
    logger.info("Connected to MongoDB and initialized Beanie.")

async def close_mongo_connection():
    """Close MongoDB connection."""
    logger.info("Closing MongoDB connection...")
    if db.client:
        db.client.close()
        logger.info("MongoDB connection closed.")

def get_database():
    """Dependency to return the default database."""
    if db.client is None:
        raise ConnectionError("Database client not initialized")
    # Motor returns the database associated with the URI by default
    return db.client.get_default_database()
