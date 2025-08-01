"""
Database configuration with connection pooling for reCONTACT
"""

from typing import AsyncGenerator, Optional
from contextlib import asynccontextmanager
import logging

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    AsyncEngine,
    async_sessionmaker
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, AsyncAdaptedQueuePool
from sqlalchemy import event, pool
from app.core.config import settings

logger = logging.getLogger(__name__)

# Create base class for models
Base = declarative_base()


class DatabaseManager:
    """Manages database connections with advanced pooling"""
    
    def __init__(self):
        self.engine: Optional[AsyncEngine] = None
        self.async_session_maker: Optional[async_sessionmaker] = None
        
    def create_engine(self) -> AsyncEngine:
        """Create async engine with optimized connection pooling"""
        
        # Connection pool settings
        pool_settings = {
            "pool_size": 20,  # Number of connections to maintain
            "max_overflow": 10,  # Maximum overflow connections
            "pool_timeout": 30,  # Timeout for getting connection from pool
            "pool_recycle": 3600,  # Recycle connections after 1 hour
            "pool_pre_ping": True,  # Test connections before using
        }
        
        # Engine settings
        engine_settings = {
            "echo": settings.DATABASE_ECHO,
            "future": True,
            "pool_class": AsyncAdaptedQueuePool,
            **pool_settings
        }
        
        # For testing, use NullPool
        if settings.TESTING:
            engine_settings["poolclass"] = NullPool
            
        # Create engine
        engine = create_async_engine(
            settings.DATABASE_URL,
            **engine_settings
        )
        
        # Add event listeners for monitoring
        @event.listens_for(engine.sync_engine, "connect")
        def receive_connect(dbapi_connection, connection_record):
            """Configure connection on connect"""
            connection_record.info['pid'] = dbapi_connection.get_backend_pid()
            
        @event.listens_for(engine.sync_engine, "checkout")
        def receive_checkout(dbapi_connection, connection_record, connection_proxy):
            """Log when connection is checked out from pool"""
            pid = connection_record.info.get('pid', 'unknown')
            logger.debug(f"Connection {pid} checked out from pool")
            
        @event.listens_for(engine.sync_engine, "checkin")
        def receive_checkin(dbapi_connection, connection_record):
            """Log when connection is returned to pool"""
            pid = connection_record.info.get('pid', 'unknown')
            logger.debug(f"Connection {pid} returned to pool")
            
        return engine
        
    async def init(self):
        """Initialize database connection"""
        self.engine = self.create_engine()
        
        # Create async session maker
        self.async_session_maker = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
        
        logger.info("Database connection initialized")
        
    async def close(self):
        """Close database connection"""
        if self.engine:
            await self.engine.dispose()
            logger.info("Database connection closed")
            
    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Provide a transactional scope for database operations"""
        async with self.async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
                
    async def health_check(self) -> bool:
        """Check database connectivity"""
        try:
            async with self.session() as session:
                await session.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
            
    def get_pool_status(self) -> dict:
        """Get connection pool status"""
        if not self.engine:
            return {"status": "not initialized"}
            
        pool = self.engine.pool
        return {
            "size": pool.size(),
            "checked_in": pool.checkedin(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "total": pool.size() + pool.overflow()
        }


# Global database manager instance
db_manager = DatabaseManager()


# Dependency for FastAPI
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get database session"""
    async with db_manager.session() as session:
        yield session


# Connection pool monitoring
class PoolMonitor:
    """Monitor and log connection pool statistics"""
    
    def __init__(self, engine: AsyncEngine):
        self.engine = engine
        
    def get_stats(self) -> dict:
        """Get current pool statistics"""
        pool = self.engine.pool
        return {
            "connections": {
                "active": pool.checkedout(),
                "idle": pool.checkedin(),
                "overflow": pool.overflow(),
                "total": pool.size() + pool.overflow()
            },
            "configuration": {
                "pool_size": pool.size(),
                "max_overflow": pool._max_overflow,
                "timeout": pool._timeout,
                "recycle": pool._recycle
            }
        }
        
    async def log_stats(self):
        """Log pool statistics"""
        stats = self.get_stats()
        logger.info(f"Connection pool stats: {stats}")


# Advanced session management
class SessionManager:
    """Advanced session management with retry logic"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        
    @asynccontextmanager
    async def transaction(self, retries: int = 3):
        """Execute database operations with retry logic"""
        last_error = None
        
        for attempt in range(retries):
            try:
                async with self.db_manager.session() as session:
                    yield session
                    return
            except Exception as e:
                last_error = e
                logger.warning(f"Transaction attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    
        raise last_error
        
    async def bulk_insert(self, objects: list, batch_size: int = 1000):
        """Bulk insert with batching"""
        async with self.db_manager.session() as session:
            for i in range(0, len(objects), batch_size):
                batch = objects[i:i + batch_size]
                session.add_all(batch)
                await session.flush()
            await session.commit()


# Initialize components
session_manager = SessionManager(db_manager)
pool_monitor = None  # Initialized after engine creation


async def init_db():
    """Initialize database and create pool monitor"""
    global pool_monitor
    await db_manager.init()
    pool_monitor = PoolMonitor(db_manager.engine)
    
    # Create tables if needed (for development)
    if settings.CREATE_TABLES_ON_START:
        async with db_manager.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)