from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.models.role import Role, UserRole, RoleType, DEFAULT_ROLES
from app.core.security import get_password_hash
from app.core.config import settings
from app.core.permissions import assign_role_to_user
import logging

logger = logging.getLogger(__name__)


async def init_db(db: AsyncSession) -> None:
    """Initialize database with default data"""
    
    # Create default roles
    await create_default_roles(db)
    
    # Create first superuser
    await create_first_superuser(db)
    
    logger.info("Database initialized successfully")


async def create_default_roles(db: AsyncSession) -> None:
    """Create default roles if they don't exist"""
    for role_type, config in DEFAULT_ROLES.items():
        result = await db.execute(
            select(Role).where(Role.role_type == role_type)
        )
        existing_role = result.scalar_one_or_none()
        
        if not existing_role:
            role = Role(
                name=role_type.value,
                role_type=role_type,
                description=config["description"],
                permissions=config["permissions"],
                rate_limit_multiplier=config["rate_limit_multiplier"],
                max_api_keys=config["max_api_keys"],
                max_searches_per_day=config["max_searches_per_day"],
                max_bulk_searches=config["max_bulk_searches"],
                can_bulk_search=config.get("can_bulk_search", False),
                can_export=config.get("can_export", True),
                requires_email_verification=config.get("requires_email_verification", True)
            )
            db.add(role)
            logger.info(f"Created role: {role_type.value}")
    
    await db.commit()


async def create_first_superuser(db: AsyncSession) -> None:
    """Create the first superuser if it doesn't exist"""
    result = await db.execute(
        select(User).where(
            (User.email == settings.FIRST_SUPERUSER) | 
            (User.username == "admin")
        )
    )
    user = result.scalar_one_or_none()
    
    if not user:
        # Create superuser
        user = User(
            email=settings.FIRST_SUPERUSER,
            username="admin",
            full_name="System Administrator",
            hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
            is_active=True,
            is_superuser=True,
            is_verified=True,
            rate_limit_tier="premium"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        # Assign admin role
        admin_role_result = await db.execute(
            select(Role).where(Role.role_type == RoleType.ADMIN)
        )
        admin_role = admin_role_result.scalar_one_or_none()
        
        if admin_role:
            await assign_role_to_user(db, user, admin_role)
        
        logger.info(f"Created superuser: {settings.FIRST_SUPERUSER}")
    else:
        logger.info("Superuser already exists")


async def assign_default_role_to_user(db: AsyncSession, user: User) -> None:
    """Assign default USER role to a new user"""
    result = await db.execute(
        select(Role).where(Role.role_type == RoleType.USER)
    )
    user_role = result.scalar_one_or_none()
    
    if user_role:
        await assign_role_to_user(db, user, user_role)
        logger.info(f"Assigned default role to user: {user.email}")