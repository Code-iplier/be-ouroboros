"""Main FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import admin, auth, health, institutions, reviews
from app.config import APP_VERSION, settings
from app.core.database import PoolConfig, close_pool, create_pool
from app.core.logging import get_logger, setup_logging
from app.middleware.logging_middleware import LoggingMiddleware
from app.utils.exceptions import ApplicationError

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):  # type: ignore
    """Application lifecycle management."""
    # Startup
    logger.info("application_startup", version=APP_VERSION)

    try:
        # Initialize database connection pool
        pool_config = PoolConfig(
            host=settings.get_db_host(),
            port=settings.get_db_port(),
            db=settings.get_db_name(),
            user=settings.get_db_user(),
            password=settings.get_db_password(),
            pool_size=settings.DB_POOL_SIZE,
        )
        await create_pool(pool_config)
        logger.info("database_pool_initialized")
    except Exception as e:
        if not settings.ALLOW_DB_FAILURE:
            logger.error("database_pool_initialization_failed", error=str(e))
            raise
        logger.warning("database_pool_initialization_skipped", error=str(e))

    yield

    # Shutdown
    logger.info("application_shutdown")
    await close_pool()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    # Setup logging
    setup_logging(log_level=settings.LOG_LEVEL, environment="development")

    # Create app with lifespan
    app = FastAPI(
        title="Engineering Colleges Backend",
        description="API for managing and reviewing engineering colleges in India",
        version=APP_VERSION,
        lifespan=lifespan,
    )

    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.get_cors_origins_list(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(LoggingMiddleware)

    # Include routers
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(institutions.router)
    app.include_router(reviews.router)
    app.include_router(admin.router)

    # Exception handlers
    @app.exception_handler(ApplicationError)
    async def application_error_handler(request, exc):
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": exc.message,
                "code": exc.code,
            },
        )

    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": "Engineering Colleges Backend",
            "version": APP_VERSION,
            "docs": "/docs",
        }

    logger.info("application_created", version=APP_VERSION)
    return app


# Create app instance
app = create_app()
