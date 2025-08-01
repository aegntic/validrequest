"""
Comprehensive logging system with correlation IDs, structured logging, and performance metrics.
"""

import logging
import json
import time
import uuid
import sys
from typing import Dict, Any, Optional, Union
from datetime import datetime
from contextlib import contextmanager
from functools import wraps
import asyncio
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
import os

# Note: python-json-logger needs to be installed
try:
    from pythonjsonlogger import jsonlogger
except ImportError:
    # Fallback if package not installed
    jsonlogger = None
    
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.core.config import settings


# Sensitive fields to mask in logs
SENSITIVE_FIELDS = {
    "password", "token", "api_key", "secret", "authorization",
    "access_token", "refresh_token", "email", "phone", "ssn",
    "credit_card", "cvv", "pin", "private_key"
}


class CorrelationIdFilter(logging.Filter):
    """Add correlation ID to all log records"""
    
    def __init__(self):
        super().__init__()
        self._correlation_id = None
    
    def set_correlation_id(self, correlation_id: str):
        self._correlation_id = correlation_id
    
    def filter(self, record):
        record.correlation_id = self._correlation_id or "no-correlation-id"
        return True


class SensitiveDataFilter(logging.Filter):
    """Mask sensitive data in log records"""
    
    def filter(self, record):
        # Mask sensitive data in message
        if hasattr(record, 'msg'):
            record.msg = self._mask_sensitive_data(record.msg)
        
        # Mask sensitive data in extra fields
        for field in dir(record):
            if not field.startswith('_') and field not in ['msg', 'message']:
                value = getattr(record, field)
                if isinstance(value, (dict, str)):
                    setattr(record, field, self._mask_sensitive_data(value))
        
        return True
    
    def _mask_sensitive_data(self, data: Union[str, dict, Any]) -> Union[str, dict, Any]:
        """Recursively mask sensitive data"""
        if isinstance(data, dict):
            masked = {}
            for key, value in data.items():
                if any(sensitive in key.lower() for sensitive in SENSITIVE_FIELDS):
                    masked[key] = "***MASKED***"
                else:
                    masked[key] = self._mask_sensitive_data(value)
            return masked
        elif isinstance(data, str):
            # Simple string masking for sensitive patterns
            for field in SENSITIVE_FIELDS:
                if field in data.lower():
                    # Mask potential sensitive data in strings
                    import re
                    # Mask email-like patterns
                    data = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '***EMAIL***', data)
                    # Mask token-like patterns (long alphanumeric strings)
                    data = re.sub(r'\b[A-Za-z0-9]{32,}\b', '***TOKEN***', data)
            return data
        elif isinstance(data, list):
            return [self._mask_sensitive_data(item) for item in data]
        else:
            return data


class PerformanceLogger:
    """Context manager for logging performance metrics"""
    
    def __init__(self, logger: logging.Logger, operation: str, **extra):
        self.logger = logger
        self.operation = operation
        self.extra = extra
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(
            f"Starting {self.operation}",
            extra={"operation": self.operation, "status": "started", **self.extra}
        )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration_ms = int((time.time() - self.start_time) * 1000)
        
        if exc_type:
            self.logger.error(
                f"Failed {self.operation}",
                extra={
                    "operation": self.operation,
                    "status": "failed",
                    "duration_ms": duration_ms,
                    "error_type": exc_type.__name__,
                    "error_message": str(exc_val),
                    **self.extra
                }
            )
        else:
            self.logger.info(
                f"Completed {self.operation}",
                extra={
                    "operation": self.operation,
                    "status": "completed",
                    "duration_ms": duration_ms,
                    **self.extra
                }
            )


def setup_logging():
    """Configure structured JSON logging with proper formatters and handlers"""
    
    # Create logs directory if it doesn't exist
    if settings.LOG_TO_FILE:
        os.makedirs("logs", exist_ok=True)
    
    # Create formatters
    if jsonlogger:
        json_formatter = jsonlogger.JsonFormatter(
            fmt="%(asctime)s %(name)s %(levelname)s %(correlation_id)s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    else:
        # Fallback JSON formatter
        class SimpleJSONFormatter(logging.Formatter):
            def format(self, record):
                log_data = {
                    "timestamp": datetime.utcnow().isoformat(),
                    "level": record.levelname,
                    "logger": record.name,
                    "message": record.getMessage(),
                    "correlation_id": getattr(record, "correlation_id", "no-correlation-id")
                }
                
                # Add extra fields
                for key, value in record.__dict__.items():
                    if key not in ["name", "msg", "args", "created", "filename", "funcName",
                                  "levelname", "levelno", "lineno", "module", "msecs",
                                  "pathname", "process", "processName", "relativeCreated",
                                  "thread", "threadName", "getMessage"]:
                        log_data[key] = value
                        
                return json.dumps(log_data)
        
        json_formatter = SimpleJSONFormatter()
    
    # Console formatter for development
    console_formatter = logging.Formatter(
        fmt="%(asctime)s [%(correlation_id)s] %(name)s %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    root_logger.handlers = []
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    if settings.LOG_FORMAT == "json":
        console_handler.setFormatter(json_formatter)
    else:
        console_handler.setFormatter(console_formatter)
    
    # Add filters
    correlation_filter = CorrelationIdFilter()
    sensitive_filter = SensitiveDataFilter()
    
    console_handler.addFilter(correlation_filter)
    console_handler.addFilter(sensitive_filter)
    
    root_logger.addHandler(console_handler)
    
    # File handlers for production
    if settings.LOG_TO_FILE:
        # Main application log
        app_file_handler = RotatingFileHandler(
            "logs/app.log",
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        app_file_handler.setFormatter(json_formatter)
        app_file_handler.addFilter(correlation_filter)
        app_file_handler.addFilter(sensitive_filter)
        root_logger.addHandler(app_file_handler)
        
        # Error log
        error_file_handler = RotatingFileHandler(
            "logs/error.log",
            maxBytes=10 * 1024 * 1024,
            backupCount=5
        )
        error_file_handler.setLevel(logging.ERROR)
        error_file_handler.setFormatter(json_formatter)
        error_file_handler.addFilter(correlation_filter)
        error_file_handler.addFilter(sensitive_filter)
        root_logger.addHandler(error_file_handler)
        
        # Performance log
        perf_logger = logging.getLogger("performance")
        perf_file_handler = TimedRotatingFileHandler(
            "logs/performance.log",
            when="midnight",
            interval=1,
            backupCount=7
        )
        perf_file_handler.setFormatter(json_formatter)
        perf_file_handler.addFilter(correlation_filter)
        perf_logger.addHandler(perf_file_handler)
        perf_logger.setLevel(logging.INFO)
        perf_logger.propagate = False
    
    # Configure third-party loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    return correlation_filter


# Global correlation filter instance
correlation_filter = setup_logging()


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name"""
    return logging.getLogger(name)


def log_performance(operation: str, **extra):
    """Decorator for logging function performance"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            logger = get_logger(func.__module__)
            with PerformanceLogger(logger, operation, **extra):
                return await func(*args, **kwargs)
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            logger = get_logger(func.__module__)
            with PerformanceLogger(logger, operation, **extra):
                return func(*args, **kwargs)
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging with correlation IDs"""
    
    def __init__(self, app):
        super().__init__(app)
        self.logger = get_logger(__name__)
        self.perf_logger = get_logger("performance")
    
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # Generate or extract correlation ID
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        
        # Set correlation ID for this request
        correlation_filter.set_correlation_id(correlation_id)
        
        # Log request
        start_time = time.time()
        
        request_data = {
            "method": request.method,
            "path": request.url.path,
            "query_params": dict(request.query_params),
            "client_host": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent"),
        }
        
        self.logger.info(
            "Request received",
            extra={
                "request": request_data,
                "type": "request"
            }
        )
        
        # Process request
        response = None
        error = None
        
        try:
            response = await call_next(request)
        except Exception as e:
            error = e
            self.logger.error(
                "Request processing failed",
                extra={
                    "request": request_data,
                    "error": str(e),
                    "type": "error"
                },
                exc_info=True
            )
            raise
        finally:
            # Calculate duration
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Log response
            response_data = {
                "status_code": response.status_code if response else 500,
                "duration_ms": duration_ms,
            }
            
            log_level = logging.INFO
            if response and response.status_code >= 400:
                log_level = logging.WARNING
            if response and response.status_code >= 500:
                log_level = logging.ERROR
            
            self.logger.log(
                log_level,
                "Request completed",
                extra={
                    "request": request_data,
                    "response": response_data,
                    "type": "response"
                }
            )
            
            # Log performance metrics
            self.perf_logger.info(
                "API request performance",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code if response else 500,
                    "duration_ms": duration_ms,
                    "type": "api_performance"
                }
            )
            
            # Add correlation ID to response headers
            if response:
                response.headers["X-Correlation-ID"] = correlation_id
            
            # Reset correlation ID
            correlation_filter.set_correlation_id(None)
        
        return response


# Utility functions for structured logging
def log_event(logger: logging.Logger, event: str, level: int = logging.INFO, **data):
    """Log a structured event with additional data"""
    logger.log(
        level,
        event,
        extra={
            "event": event,
            "event_data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


def log_metric(metric_name: str, value: Union[int, float], unit: str = None, **tags):
    """Log a metric for monitoring"""
    perf_logger = get_logger("performance")
    perf_logger.info(
        f"Metric: {metric_name}",
        extra={
            "metric_name": metric_name,
            "metric_value": value,
            "metric_unit": unit,
            "metric_tags": tags,
            "type": "metric"
        }
    )


# Context manager for correlation ID
@contextmanager
def correlation_context(correlation_id: str):
    """Context manager to set correlation ID for a block of code"""
    old_id = getattr(correlation_filter, '_correlation_id', None)
    correlation_filter.set_correlation_id(correlation_id)
    try:
        yield
    finally:
        correlation_filter.set_correlation_id(old_id)