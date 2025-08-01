from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import logging
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.api.v1.api import api_router
from app.services.redis_service import redis_service
from app.db.session import async_engine
from app.db.base_class import Base
from app.core.logging import (
    get_logger, LoggingMiddleware, log_event, 
    log_metric, correlation_context
)
from app.core.cors import get_allowed_origins, is_origin_allowed, handle_preflight
from app.core.rate_limit import (
    limiter, check_rate_limit, add_rate_limit_headers,
    custom_rate_limit_exceeded_handler, get_rate_limit_status
)

# Get logger instance
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    log_event(logger, "application_startup", status="starting")
    
    try:
        # Connect to Redis
        log_event(logger, "redis_connection", status="connecting")
        await redis_service.connect()
        log_event(logger, "redis_connection", status="connected")
        
        # Create database tables
        log_event(logger, "database_setup", status="creating_tables")
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        log_event(logger, "database_setup", status="tables_created")
        
        # Initialize database with default data
        from app.db.session import AsyncSessionLocal
        from app.db.init_db import init_db
        async with AsyncSessionLocal() as db:
            await init_db(db)
        log_event(logger, "database_setup", status="initialized")
        
        log_event(logger, "application_startup", status="completed")
        log_metric("startup_time", time.time(), unit="seconds")
        
    except Exception as e:
        log_event(
            logger, 
            "application_startup", 
            level=logging.ERROR,
            status="failed",
            error=str(e)
        )
        raise
    
    yield
    
    # Shutdown
    log_event(logger, "application_shutdown", status="starting")
    
    try:
        await redis_service.disconnect()
        log_event(logger, "redis_connection", status="disconnected")
        
        await async_engine.dispose()
        log_event(logger, "database_connection", status="closed")
        
        log_event(logger, "application_shutdown", status="completed")
        
    except Exception as e:
        log_event(
            logger,
            "application_shutdown",
            level=logging.ERROR,
            status="failed",
            error=str(e)
        )


# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, custom_rate_limit_exceeded_handler)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# Configure CORS with proper settings
cors_origins = get_allowed_origins()

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,  # Allow cookies and authorization headers
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],  # All common HTTP methods
    allow_headers=[
        "Accept",
        "Accept-Language",
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "X-CSRF-Token",
        "X-Correlation-ID",
        "X-Request-ID",
        "X-API-Key",
        "User-Agent",
        "Origin",
        "Referer",
        "Cache-Control",
        "Pragma",
        "Expires",
        "Sec-WebSocket-Key",
        "Sec-WebSocket-Version",
        "Sec-WebSocket-Protocol",
        "Sec-WebSocket-Accept",
    ],
    expose_headers=[
        "Content-Type",
        "Content-Length",
        "X-Process-Time",
        "X-Request-ID",
        "X-Correlation-ID",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "X-RateLimit-Reset",
        "Location",
        "ETag",
        "Cache-Control",
        "Last-Modified",
    ],
    max_age=settings.CORS_MAX_AGE,  # 24 hours preflight cache by default
)


# Add WebSocket origin validation middleware
@app.middleware("http")
async def validate_websocket_origin(request: Request, call_next):
    """Validate WebSocket connections have proper origins"""
    if request.url.path.startswith("/api/v1/ws") or request.url.path == "/ws":
        origin = request.headers.get("origin", "")
        
        if not is_origin_allowed(origin):
            # Log rejected WebSocket connection attempt
            log_event(
                logger,
                "websocket_origin_rejected",
                level=logging.WARNING,
                origin=origin,
                path=request.url.path,
                client_host=request.client.host if request.client else "unknown"
            )
            return JSONResponse(
                status_code=403,
                content={"detail": "WebSocket origin not allowed"}
            )
    
    return await call_next(request)


# Add request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Add rate limit headers middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    return await add_rate_limit_headers(request, call_next)


# Add security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    
    # Get correlation ID from request if available
    correlation_id = request.headers.get("X-Correlation-ID", "unknown")
    
    with correlation_context(correlation_id):
        log_event(
            logger,
            "unhandled_exception",
            level=logging.ERROR,
            exception_type=type(exc).__name__,
            exception_message=str(exc),
            request_path=request.url.path,
            request_method=request.method,
            traceback=traceback.format_exc()
        )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "type": "internal_error",
            "correlation_id": correlation_id
        }
    )


# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to VALID REQUEST API - Advanced OSINT Contact Discovery Platform",
        "platform": "VALID REQUEST",
        "subtitle": "reCONTACT // reCONNECT",
        "company": "ae.ltd",
        "domain": "validre.quest",
        "version": settings.VERSION,
        "docs": f"{settings.API_V1_STR}/docs",
        "health": f"{settings.API_V1_STR}/health"
    }


# Handle OPTIONS requests for CORS preflight
@app.options("/{path:path}")
async def options_handler(request: Request):
    """Handle CORS preflight requests"""
    return await handle_preflight(request)


# Public rate-limited endpoint example
@app.get("/api/v1/public/search")
@limiter.limit("5/minute")
async def public_search(request: Request, query: str):
    """Public search endpoint with strict rate limiting"""
    return {
        "message": "This is a rate-limited public endpoint",
        "query": query,
        "limit": "5 requests per minute"
    }