"""
Mythology Gaming API - Main Entry Point
FastAPI application with lifecycle management
"""
import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import get_settings
from config.logging_config import configure_logging, LOGGER_API
from api.routes import router as api_router
from database import (
    init_neo4j_connection,
    close_neo4j_connection,
    init_postgres_connection,
    close_postgres_connection,
    init_redis_connection,
    close_redis_connection
)
from engines import get_lore_engine, get_dharma_engine, get_timeline_engine

# Configure logging
configure_logging(level=logging.INFO)
logger = logging.getLogger(LOGGER_API)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown of all services
    """
    logger.info("Starting Mythology Gaming API...")
    
    try:
        # Initialize database connections
        logger.info("Initializing database connections...")
        
        await init_neo4j_connection()
        logger.info("Neo4j connection established")
        
        await init_postgres_connection()
        logger.info("PostgreSQL connection established")
        
        await init_redis_connection()
        logger.info("Redis connection established")
        
        # Initialize engines
        logger.info("Initializing core engines...")
        
        lore_engine = get_lore_engine()
        await lore_engine.initialize()
        
        dharma_engine = get_dharma_engine()
        await dharma_engine.initialize()
        
        timeline_engine = get_timeline_engine()
        await timeline_engine.initialize()
        
        logger.info(f"{settings.app_name} v{settings.api.version} is ready")
        logger.info(f"API documentation available at {settings.api.docs_url}")
        
        yield
    
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    
    finally:
        # Shutdown connections
        logger.info("Shutting down Mythology Gaming API...")
        
        await close_neo4j_connection()
        await close_postgres_connection()
        await close_redis_connection()
        
        logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.api.title,
    description=settings.api.description,
    version=settings.api.version,
    docs_url=settings.api.docs_url,
    openapi_url=settings.api.openapi_url,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.app_name,
        "version": settings.api.version,
        "description": "Canonical truth engine for Indian mythology-based games",
        "docs": settings.api.docs_url,
        "engines": {
            "lore": "/api/v1/lore",
            "dharma": "/api/v1/dharma",
            "timeline": "/api/v1/timeline"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=settings.api.debug
    )
