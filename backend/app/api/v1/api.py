from fastapi import APIRouter
from app.api.v1.endpoints import health, search, websocket, auth, public_search, admin, oauth, supabase_auth

api_router = APIRouter()

# Include routers
api_router.include_router(
    health.router,
    prefix="/health",
    tags=["health"]
)

api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"]
)

api_router.include_router(
    oauth.router,
    prefix="/auth",
    tags=["authentication", "oauth"]
)

api_router.include_router(
    search.router,
    prefix="/search",
    tags=["search"]
)

api_router.include_router(
    public_search.router,
    prefix="/public",
    tags=["public"]
)

api_router.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"]
)

api_router.include_router(
    websocket.router,
    tags=["websocket"]
)

# Supabase authentication endpoints
api_router.include_router(
    supabase_auth.router,
    prefix="/supabase",
    tags=["supabase-auth"]
)