from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.core.exceptions import setup_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle startup and shutdown events (async-first setup).
    """
    await connect_to_mongo()
    yield
    await close_mongo_connection()

def create_application() -> FastAPI:
    """Application factory definition."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        lifespan=lifespan,
    )

    # Set up global CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Update this to specific origins in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register global exception handlers
    setup_exception_handlers(app)

    # Include routers
    from app.routes.auth import router as auth_router
    from app.routes.resume import router as resume_router
    from app.routes.jobs import router as jobs_router
    
    app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["Auth"])
    app.include_router(resume_router, prefix=f"{settings.API_V1_STR}/resume", tags=["Resume"])
    app.include_router(jobs_router, prefix=f"{settings.API_V1_STR}/jobs", tags=["Jobs"])

    return app

app = create_application()

@app.get("/health", tags=["Health"])
async def health_check():
    """Global health check route."""
    return {
        "status": "up",
        "environment": settings.ENV,
        "project": settings.PROJECT_NAME
    }
