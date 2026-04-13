"""
Main FastAPI Application
Entry point for the ML Decision Override System
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from config.settings import config
from api.routes import router
from utils.logging_config import setup_logging
from database.connection import DatabaseConnection

# Setup logging
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("=" * 50)
    logger.info("ML Decision Override System Starting Up")
    logger.info(f"Environment: {config.ENVIRONMENT}")
    logger.info(f"Debug Mode: {config.DEBUG}")
    logger.info("=" * 50)
    
    try:
        DatabaseConnection.initialize_pool()
        logger.info("Database connection pool initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("=" * 50)
    logger.info("ML Decision Override System Shutting Down")
    logger.info("=" * 50)


# Create FastAPI application
app = FastAPI(
    title="ML Decision Override System API",
    description="Intelligent ML-Driven Decision Override & Risk Control System",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint"""
    return {
        "message": "ML Decision Override System API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting Uvicorn server on {config.APP_HOST}:{config.APP_PORT}")
    
    uvicorn.run(
        app,
        host=config.APP_HOST,
        port=config.APP_PORT,
        workers=config.MAX_WORKERS,
        reload=config.DEBUG,
        log_level="debug" if config.DEBUG else "info"
    )
