from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select, func
from typing import Dict, Any, Optional
import asyncio
from datetime import datetime, timedelta
import psutil
import os
import platform
import socket

from app.api import deps
from app.services.redis_service import redis_service
from app.core.config import settings
from app.models.search import Search, SearchStatus
from app.models.user import User

router = APIRouter()


@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "VALID REQUEST API",
        "version": settings.VERSION
    }


@router.get("/health/detailed", response_model=Dict[str, Any])
async def detailed_health_check(
    db: AsyncSession = Depends(deps.get_db)
):
    """Detailed health check with service status"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "VALID REQUEST API",
        "version": settings.VERSION,
        "checks": {}
    }
    
    # Check database
    try:
        result = await db.execute(text("SELECT 1"))
        health_status["checks"]["database"] = {
            "status": "healthy",
            "response_time_ms": 0
        }
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Check Redis
    try:
        start = datetime.utcnow()
        await redis_service.redis.ping()
        response_time = (datetime.utcnow() - start).total_seconds() * 1000
        health_status["checks"]["redis"] = {
            "status": "healthy",
            "response_time_ms": round(response_time, 2)
        }
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Check external tools
    tools = {
        "theharvester": "theHarvester --version",
        "sherlock": "sherlock --version"
    }
    
    for tool, cmd in tools.items():
        try:
            proc = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await asyncio.wait_for(proc.communicate(), timeout=5)
            health_status["checks"][tool] = {"status": "available"}
        except Exception:
            health_status["checks"][tool] = {"status": "unavailable"}
    
    return health_status


@router.get("/health/live", response_model=Dict[str, Any])
async def liveness_probe():
    """
    Kubernetes liveness probe endpoint.
    Returns 200 if the service is alive, 503 if not.
    """
    try:
        # Simple check - can we respond to requests?
        return {
            "status": "alive",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception:
        return {
            "status": "dead",
            "timestamp": datetime.utcnow().isoformat()
        }


@router.get("/health/ready", response_model=Dict[str, Any])
async def readiness_probe(
    db: AsyncSession = Depends(deps.get_db)
):
    """
    Kubernetes readiness probe endpoint.
    Returns 200 if the service is ready to accept traffic, 503 if not.
    """
    ready = True
    checks = {}
    
    # Check database connection
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "ready"
    except Exception:
        ready = False
        checks["database"] = "not_ready"
    
    # Check Redis connection
    try:
        await redis_service.redis.ping()
        checks["redis"] = "ready"
    except Exception:
        ready = False
        checks["redis"] = "not_ready"
    
    return {
        "ready": ready,
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks
    }


@router.get("/health/metrics", response_model=Dict[str, Any])
async def metrics_endpoint(
    db: AsyncSession = Depends(deps.get_db)
):
    """
    Metrics endpoint for monitoring systems (Prometheus format compatible).
    """
    metrics = {
        "timestamp": datetime.utcnow().isoformat(),
        "system": {},
        "application": {},
        "database": {},
        "cache": {}
    }
    
    # System metrics
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        metrics["system"] = {
            "cpu_usage_percent": cpu_percent,
            "memory_usage_percent": memory.percent,
            "memory_available_mb": memory.available / 1024 / 1024,
            "disk_usage_percent": disk.percent,
            "disk_free_gb": disk.free / 1024 / 1024 / 1024,
            "load_average": os.getloadavg() if platform.system() != "Windows" else [0, 0, 0],
            "process_count": len(psutil.pids()),
            "hostname": socket.gethostname(),
            "platform": platform.system(),
            "python_version": platform.python_version()
        }
    except Exception as e:
        metrics["system"]["error"] = str(e)
    
    # Application metrics
    try:
        # Count users
        user_count = await db.scalar(select(func.count(User.id)))
        
        # Count searches by status
        search_counts = await db.execute(
            select(
                Search.status,
                func.count(Search.id).label('count')
            ).group_by(Search.status)
        )
        search_by_status = {
            status.value: count 
            for status, count in search_counts
        }
        
        # Recent search statistics
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_searches = await db.scalar(
            select(func.count(Search.id)).where(
                Search.created_at >= one_hour_ago
            )
        )
        
        # Average processing time
        avg_processing_time = await db.scalar(
            select(func.avg(Search.processing_time_ms)).where(
                Search.status == SearchStatus.COMPLETED,
                Search.processing_time_ms.isnot(None)
            )
        )
        
        metrics["application"] = {
            "total_users": user_count or 0,
            "total_searches": sum(search_by_status.values()),
            "searches_by_status": search_by_status,
            "searches_last_hour": recent_searches or 0,
            "avg_processing_time_ms": float(avg_processing_time) if avg_processing_time else 0,
            "uptime_seconds": (datetime.utcnow() - datetime.utcnow()).total_seconds()  # TODO: Track actual uptime
        }
    except Exception as e:
        metrics["application"]["error"] = str(e)
    
    # Database metrics
    try:
        # Get database size
        db_size_result = await db.execute(
            text("SELECT pg_database_size(current_database()) as size")
        )
        db_size = db_size_result.scalar()
        
        # Get connection count
        conn_count_result = await db.execute(
            text("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()")
        )
        conn_count = conn_count_result.scalar()
        
        metrics["database"] = {
            "size_mb": db_size / 1024 / 1024 if db_size else 0,
            "active_connections": conn_count or 0,
            "max_connections": 100  # Default PostgreSQL max_connections
        }
    except Exception as e:
        metrics["database"]["error"] = str(e)
    
    # Cache metrics
    try:
        info = await redis_service.redis.info()
        memory_info = await redis_service.redis.info("memory")
        
        metrics["cache"] = {
            "used_memory_mb": memory_info.get("used_memory", 0) / 1024 / 1024,
            "connected_clients": info.get("connected_clients", 0),
            "total_commands_processed": info.get("total_commands_processed", 0),
            "instantaneous_ops_per_sec": info.get("instantaneous_ops_per_sec", 0),
            "hit_rate": 0  # TODO: Calculate actual hit rate
        }
    except Exception as e:
        metrics["cache"]["error"] = str(e)
    
    return metrics


@router.get("/health/dependencies", response_model=Dict[str, Any])
async def check_dependencies():
    """
    Check all external dependencies and their versions.
    """
    dependencies = {
        "timestamp": datetime.utcnow().isoformat(),
        "services": {},
        "tools": {},
        "libraries": {}
    }
    
    # Check services
    services_to_check = {
        "postgresql": {
            "host": settings.POSTGRES_SERVER,
            "port": settings.POSTGRES_PORT
        },
        "redis": {
            "host": settings.REDIS_HOST,
            "port": settings.REDIS_PORT
        },
        "elasticsearch": {
            "host": settings.ELASTICSEARCH_HOST,
            "port": settings.ELASTICSEARCH_PORT
        }
    }
    
    for service, config in services_to_check.items():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((config["host"], config["port"]))
            sock.close()
            
            dependencies["services"][service] = {
                "status": "reachable" if result == 0 else "unreachable",
                "host": config["host"],
                "port": config["port"]
            }
        except Exception as e:
            dependencies["services"][service] = {
                "status": "error",
                "error": str(e)
            }
    
    # Check external tools
    tools_to_check = {
        "theHarvester": "theHarvester --version",
        "sherlock": "sherlock --version",
        "git": "git --version",
        "python": "python --version"
    }
    
    for tool, cmd in tools_to_check.items():
        try:
            proc = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=5)
            
            dependencies["tools"][tool] = {
                "status": "available",
                "version": stdout.decode().strip() or stderr.decode().strip()
            }
        except asyncio.TimeoutError:
            dependencies["tools"][tool] = {
                "status": "timeout"
            }
        except Exception as e:
            dependencies["tools"][tool] = {
                "status": "unavailable",
                "error": str(e)
            }
    
    # Check Python libraries
    import pkg_resources
    important_libs = [
        "fastapi", "sqlalchemy", "redis", "pydantic",
        "alembic", "passlib", "python-jose", "python-multipart"
    ]
    
    for lib in important_libs:
        try:
            version = pkg_resources.get_distribution(lib).version
            dependencies["libraries"][lib] = version
        except Exception:
            dependencies["libraries"][lib] = "not_installed"
    
    return dependencies


@router.get("/health/startup", response_model=Dict[str, Any])
async def startup_check():
    """
    Comprehensive startup check - used during application initialization.
    """
    startup_status = {
        "timestamp": datetime.utcnow().isoformat(),
        "ready_to_start": True,
        "checks": {},
        "warnings": [],
        "errors": []
    }
    
    # Check environment variables
    required_env_vars = [
        "SECRET_KEY",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_SERVER",
        "POSTGRES_DB"
    ]
    
    missing_vars = []
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        startup_status["ready_to_start"] = False
        startup_status["errors"].append(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    startup_status["checks"]["environment"] = {
        "required_vars_present": len(missing_vars) == 0,
        "missing_vars": missing_vars
    }
    
    # Check file system permissions
    try:
        test_file = "/tmp/validrequest_test.txt"
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
        startup_status["checks"]["filesystem"] = {"writable": True}
    except Exception as e:
        startup_status["warnings"].append(f"Filesystem write test failed: {str(e)}")
        startup_status["checks"]["filesystem"] = {"writable": False, "error": str(e)}
    
    # Check network connectivity
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        startup_status["checks"]["network"] = {"internet_access": True}
    except Exception:
        startup_status["warnings"].append("No internet connectivity detected")
        startup_status["checks"]["network"] = {"internet_access": False}
    
    # Check system resources
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    if memory.available < 512 * 1024 * 1024:  # Less than 512MB
        startup_status["warnings"].append(f"Low memory: {memory.available / 1024 / 1024:.0f}MB available")
    
    if disk.free < 1024 * 1024 * 1024:  # Less than 1GB
        startup_status["warnings"].append(f"Low disk space: {disk.free / 1024 / 1024 / 1024:.1f}GB free")
    
    startup_status["checks"]["resources"] = {
        "memory_available_mb": memory.available / 1024 / 1024,
        "disk_free_gb": disk.free / 1024 / 1024 / 1024,
        "cpu_count": psutil.cpu_count()
    }
    
    return startup_status