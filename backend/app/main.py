"""
FastAPI Main Application
Entry point for ConfiTalk Cloud Backend
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db
from app.api.routes import health, student, teacher, session, webhooks

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting ConfiTalk Cloud Backend...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")

    # Initialize database connection
    await init_db()

    logger.info("Application started successfully")

    yield

    # Shutdown
    logger.info("Shutting down ConfiTalk Cloud Backend...")


# Create FastAPI app
app = FastAPI(
    title="ConfiTalk Cloud API",
    description="Multi-tenant SaaS platform for IELTS speaking preparation with adaptive bilingual coaching",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["Webhooks"])
app.include_router(student.router, prefix="/api/student", tags=["Student"])
app.include_router(teacher.router, prefix="/api/teacher", tags=["Teacher"])
app.include_router(session.router, prefix="/api/sessions", tags=["Sessions"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "ConfiTalk Cloud API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs" if settings.ENVIRONMENT != "production" else "disabled"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development"
    )
