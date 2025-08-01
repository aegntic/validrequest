from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
from app.crud.base import CRUDBase
from app.models.audit_log import AuditLog, AuditAction
from datetime import datetime, timedelta
from ipaddress import ip_address as parse_ip_address


class CRUDAuditLog(CRUDBase[AuditLog, Dict[str, Any], Dict[str, Any]]):
    async def create_log(
        self,
        db: AsyncSession,
        *,
        action: AuditAction,
        resource_type: str,
        resource_id: Optional[str] = None,
        user_id: Optional[int] = None,
        api_key_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        request_method: Optional[str] = None,
        request_path: Optional[str] = None,
        request_body: Optional[Dict[str, Any]] = None,
        response_status: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AuditLog:
        """Create a new audit log entry"""
        audit_log = AuditLog(
            user_id=user_id,
            api_key_id=api_key_id,
            ip_address=ip_address,
            user_agent=user_agent,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            request_method=request_method,
            request_path=request_path,
            request_body=request_body,
            response_status=response_status,
            old_values=old_values,
            new_values=new_values,
            metadata=metadata or {}
        )
        
        db.add(audit_log)
        await db.commit()
        await db.refresh(audit_log)
        return audit_log

    async def get_user_logs(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        action: Optional[AuditAction] = None,
        resource_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        """Get audit logs for a specific user"""
        query = select(AuditLog).filter(AuditLog.user_id == user_id)
        
        if action:
            query = query.filter(AuditLog.action == action)
        if resource_type:
            query = query.filter(AuditLog.resource_type == resource_type)
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)
            
        query = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_resource_logs(
        self,
        db: AsyncSession,
        *,
        resource_type: str,
        resource_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        """Get audit logs for a specific resource"""
        query = select(AuditLog).filter(
            and_(
                AuditLog.resource_type == resource_type,
                AuditLog.resource_id == resource_id
            )
        ).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_logs_by_ip(
        self,
        db: AsyncSession,
        *,
        ip_address: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        """Get audit logs from a specific IP address"""
        query = select(AuditLog).filter(AuditLog.ip_address == ip_address)
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)
            
        query = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_suspicious_activity(
        self,
        db: AsyncSession,
        *,
        threshold: int = 100,
        time_window_minutes: int = 60
    ) -> List[Dict[str, Any]]:
        """Detect suspicious activity based on request patterns"""
        since_time = datetime.utcnow() - timedelta(minutes=time_window_minutes)
        
        # Get IPs with high request counts
        ip_query = select(
            AuditLog.ip_address,
            func.count(AuditLog.id).label("request_count"),
            func.count(func.distinct(AuditLog.user_id)).label("user_count"),
            func.count(func.distinct(AuditLog.action)).label("action_types")
        ).filter(
            AuditLog.created_at >= since_time
        ).group_by(
            AuditLog.ip_address
        ).having(
            func.count(AuditLog.id) >= threshold
        )
        
        result = await db.execute(ip_query)
        suspicious_ips = []
        
        for row in result:
            suspicious_ips.append({
                "ip_address": row.ip_address,
                "request_count": row.request_count,
                "user_count": row.user_count,
                "action_types": row.action_types,
                "time_window_minutes": time_window_minutes
            })
            
        return suspicious_ips

    async def get_failed_login_attempts(
        self,
        db: AsyncSession,
        *,
        user_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        hours: int = 24,
        limit: int = 100
    ) -> List[AuditLog]:
        """Get failed login attempts"""
        since_time = datetime.utcnow() - timedelta(hours=hours)
        
        query = select(AuditLog).filter(
            and_(
                AuditLog.action == AuditAction.LOGIN,
                AuditLog.response_status == 401,  # Unauthorized
                AuditLog.created_at >= since_time
            )
        )
        
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        if ip_address:
            query = query.filter(AuditLog.ip_address == ip_address)
            
        query = query.order_by(AuditLog.created_at.desc()).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_action_statistics(
        self,
        db: AsyncSession,
        *,
        days: int = 30,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get statistics about actions performed"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        # Base query
        query = select(
            AuditLog.action,
            func.count(AuditLog.id).label("count"),
            func.count(func.distinct(AuditLog.user_id)).label("unique_users")
        ).filter(AuditLog.created_at >= since_date)
        
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
            
        query = query.group_by(AuditLog.action)
        
        result = await db.execute(query)
        
        statistics = {
            "period_days": days,
            "actions": {}
        }
        
        total_actions = 0
        for row in result:
            statistics["actions"][row.action.value] = {
                "count": row.count,
                "unique_users": row.unique_users
            }
            total_actions += row.count
            
        statistics["total_actions"] = total_actions
        
        # Get hourly distribution
        hour_query = select(
            func.extract('hour', AuditLog.created_at).label("hour"),
            func.count(AuditLog.id).label("count")
        ).filter(AuditLog.created_at >= since_date)
        
        if user_id:
            hour_query = hour_query.filter(AuditLog.user_id == user_id)
            
        hour_query = hour_query.group_by("hour")
        
        hour_result = await db.execute(hour_query)
        statistics["hourly_distribution"] = {
            int(row.hour): row.count for row in hour_result
        }
        
        return statistics

    async def clean_old_logs(
        self, db: AsyncSession, *, days_to_keep: int = 365
    ) -> int:
        """Delete old audit logs"""
        cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        # Get logs to delete
        result = await db.execute(
            select(AuditLog.id).filter(AuditLog.created_at < cutoff_date)
        )
        log_ids = [row[0] for row in result.fetchall()]
        
        if log_ids:
            # Delete in batches to avoid locking
            batch_size = 1000
            for i in range(0, len(log_ids), batch_size):
                batch_ids = log_ids[i:i + batch_size]
                await db.execute(
                    select(AuditLog).filter(AuditLog.id.in_(batch_ids))
                )
                for log_id in batch_ids:
                    log = await self.get(db, id=log_id)
                    if log:
                        await db.delete(log)
                        
                await db.commit()
                
        return len(log_ids)

    async def export_logs(
        self,
        db: AsyncSession,
        *,
        start_date: datetime,
        end_date: datetime,
        format: str = "json"
    ) -> List[Dict[str, Any]]:
        """Export audit logs for a date range"""
        query = select(AuditLog).filter(
            and_(
                AuditLog.created_at >= start_date,
                AuditLog.created_at <= end_date
            )
        ).order_by(AuditLog.created_at)
        
        result = await db.execute(query)
        logs = result.scalars().all()
        
        # Convert to exportable format
        export_data = []
        for log in logs:
            export_data.append({
                "id": log.id,
                "timestamp": log.created_at.isoformat(),
                "user_id": log.user_id,
                "api_key_id": log.api_key_id,
                "ip_address": str(log.ip_address) if log.ip_address else None,
                "user_agent": log.user_agent,
                "action": log.action.value,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "request_method": log.request_method,
                "request_path": log.request_path,
                "response_status": log.response_status,
                "metadata": log.metadata
            })
            
        return export_data


audit_log = CRUDAuditLog(AuditLog)