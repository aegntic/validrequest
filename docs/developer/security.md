# Security Best Practices

This document outlines security best practices for RECONTACTICAL REMIX development, deployment, and usage.

## Security Architecture

### Defense in Depth
RECONTACTICAL REMIX implements multiple layers of security:

1. **Network Security**: HTTPS/TLS encryption, firewall rules
2. **Application Security**: Input validation, authentication, authorization
3. **Data Security**: Encryption at rest and in transit
4. **Infrastructure Security**: Container isolation, secrets management
5. **Operational Security**: Monitoring, logging, incident response

## Authentication & Authorization

### JWT Token Security

**Token Generation:**
```python
# Use strong secrets and proper algorithms
SECRET_KEY = secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Include essential claims only
payload = {
    "sub": str(user.id),
    "exp": datetime.utcnow() + expires_delta,
    "type": "access",
    "iat": datetime.utcnow()
}
```

**Token Validation:**
```python
# Always validate tokens server-side
def verify_token(token: str):
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        raise HTTPException(401, "Invalid token")
```

**Best Practices:**
- Use secure random secret keys (minimum 256 bits)
- Implement token rotation for long-lived sessions
- Set appropriate expiration times (30 minutes for access tokens)
- Validate all token claims (exp, iat, sub, type)
- Use HTTPS only for token transmission

### API Key Security

**Key Generation:**
```python
import secrets
import hashlib

def generate_api_key():
    # Generate cryptographically secure random key
    key = f"sk_{'live' if PRODUCTION else 'test'}_{secrets.token_urlsafe(32)}"
    # Store hashed version in database
    hashed = hashlib.sha256(key.encode()).hexdigest()
    return key, hashed
```

**Key Validation:**
```python
def validate_api_key(provided_key: str):
    hashed_key = hashlib.sha256(provided_key.encode()).hexdigest()
    # Compare with stored hash
    return stored_key_hash == hashed_key
```

**Best Practices:**
- Store only hashed versions of API keys
- Implement key rotation capabilities
- Use prefixed keys for easy identification (sk_live_, sk_test_)
- Monitor API key usage for anomalies
- Implement key-specific rate limits

## Input Validation & Sanitization

### Query Sanitization

**Input Validation:**
```python
import re
from email_validator import validate_email

def sanitize_input(input_str: str) -> str:
    # Remove dangerous characters
    sanitized = re.sub(r'[<>"\';]', '', input_str.strip())
    
    # Limit length
    if len(sanitized) > 1000:
        raise ValueError("Input too long")
    
    return sanitized

def validate_search_query(query: str) -> str:
    # Detect query type and validate accordingly
    query = sanitize_input(query)
    
    if '@' in query:
        # Validate email format
        try:
            validate_email(query)
        except EmailNotValidError:
            raise ValueError("Invalid email format")
    
    return query
```

**SQL Injection Prevention:**
```python
# Use parameterized queries with SQLAlchemy
def get_user_searches(user_id: str, limit: int = 10):
    # GOOD: Parameterized query
    query = select(Search).where(
        Search.user_id == user_id
    ).limit(limit)
    
    # BAD: String concatenation (vulnerable)
    # query = f"SELECT * FROM searches WHERE user_id = '{user_id}'"
```

**XSS Prevention:**
```python
import html

def sanitize_output(text: str) -> str:
    # Escape HTML characters
    return html.escape(text)

# Frontend sanitization
function sanitizeHtml(text: string): string {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
```

## Command Injection Prevention

### OSINT Tool Execution

**Secure Command Execution:**
```python
import subprocess
import shlex

async def run_theharvester(domain: str) -> dict:
    # Validate domain input
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        raise ValueError("Invalid domain format")
    
    # Use subprocess with argument list (not shell=True)
    cmd = [
        "theHarvester",
        "-d", domain,
        "-b", "all",
        "-f", "/tmp/output"
    ]
    
    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,  # Argument list prevents injection
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            timeout=30  # Prevent hanging
        )
        
        stdout, stderr = await process.communicate()
        return parse_output(stdout.decode())
        
    except asyncio.TimeoutError:
        process.kill()
        raise Exception("Command timeout")
```

**Input Validation for Commands:**
```python
def validate_command_input(input_value: str, input_type: str) -> str:
    """Validate inputs before passing to external commands."""
    
    validators = {
        'domain': r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        'username': r'^[a-zA-Z0-9._-]{3,50}$',
        'phone': r'^\+?[1-9]\d{1,14}$'
    }
    
    pattern = validators.get(input_type)
    if not pattern or not re.match(pattern, input_value):
        raise ValueError(f"Invalid {input_type} format")
    
    return input_value
```

## Rate Limiting & DoS Protection

### Advanced Rate Limiting

**Sliding Window Implementation:**
```python
import time
from collections import defaultdict

class SlidingWindowRateLimit:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)
    
    def is_allowed(self, identifier: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds
        
        # Remove old requests
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        # Check if under limit
        if len(self.requests[identifier]) < self.max_requests:
            self.requests[identifier].append(now)
            return True
        
        return False
```

**Distributed Rate Limiting with Redis:**
```python
import redis.asyncio as redis

class RedisRateLimit:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def is_allowed(self, key: str, limit: int, window: int) -> bool:
        current = await self.redis.incr(key)
        
        if current == 1:
            await self.redis.expire(key, window)
        
        return current <= limit
```

### DoS Protection Strategies

1. **Request Size Limits**
```python
# Limit request body size
MAX_REQUEST_SIZE = 1024 * 1024  # 1MB

@app.middleware("http")
async def limit_upload_size(request: Request, call_next):
    if request.headers.get("content-length"):
        content_length = int(request.headers["content-length"])
        if content_length > MAX_REQUEST_SIZE:
            raise HTTPException(413, "Request too large")
    
    return await call_next(request)
```

2. **Connection Limits**
```python
# Gunicorn configuration
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
timeout = 30
```

3. **Query Complexity Limits**
```python
def validate_search_complexity(query: dict) -> bool:
    # Limit bulk search size
    if 'queries' in query and len(query['queries']) > 10:
        raise ValueError("Too many queries in bulk search")
    
    # Limit search sources
    if 'sources' in query and len(query['sources']) > 5:
        raise ValueError("Too many sources specified")
    
    return True
```

## Data Protection

### Encryption at Rest

**Database Encryption:**
```python
# PostgreSQL encryption configuration
DATABASE_URL = "postgresql://user:pass@host/db?sslmode=require"

# Encrypt sensitive fields
from cryptography.fernet import Fernet

class EncryptedField:
    def __init__(self, key: bytes):
        self.cipher = Fernet(key)
    
    def encrypt(self, data: str) -> bytes:
        return self.cipher.encrypt(data.encode())
    
    def decrypt(self, encrypted_data: bytes) -> str:
        return self.cipher.decrypt(encrypted_data).decode()
```

**Redis Encryption:**
```python
# Redis with TLS
redis_client = redis.from_url(
    "rediss://localhost:6379",  # rediss for TLS
    ssl_cert_reqs="required",
    ssl_ca_certs="/path/to/ca.crt"
)
```

### Encryption in Transit

**HTTPS Configuration:**
```nginx
server {
    listen 443 ssl http2;
    server_name api.recontactical.com;
    
    # SSL configuration
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=63072000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    
    location / {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Secrets Management

### Environment Variables

**Production Secrets:**
```bash
# Use strong, random secrets
SECRET_KEY=$(openssl rand -base64 32)
DATABASE_PASSWORD=$(openssl rand -base64 24)
REDIS_PASSWORD=$(openssl rand -base64 24)

# Never commit secrets to version control
echo "SECRET_KEY=*" >> .gitignore
```

**Docker Secrets:**
```yaml
version: '3.8'
services:
  backend:
    image: recontactical/backend
    secrets:
      - database_password
      - secret_key
    environment:
      DATABASE_PASSWORD_FILE: /run/secrets/database_password
      SECRET_KEY_FILE: /run/secrets/secret_key

secrets:
  database_password:
    external: true
  secret_key:
    external: true
```

### Key Rotation

**Automated Key Rotation:**
```python
import schedule
import time

def rotate_api_keys():
    """Rotate API keys older than 90 days."""
    old_keys = get_keys_older_than(days=90)
    
    for key in old_keys:
        new_key = generate_api_key()
        notify_user_of_rotation(key.user_id, new_key)
        deactivate_key(key.id, grace_period_days=7)

# Schedule rotation
schedule.every().day.at("02:00").do(rotate_api_keys)
```

## Logging & Monitoring

### Security Event Logging

**Comprehensive Audit Logging:**
```python
import logging
from datetime import datetime

# Security logger
security_logger = logging.getLogger('security')
security_logger.setLevel(logging.INFO)

def log_security_event(event_type: str, user_id: str, details: dict):
    """Log security-relevant events."""
    log_entry = {
        'timestamp': datetime.utcnow().isoformat(),
        'event_type': event_type,
        'user_id': user_id,
        'ip_address': get_client_ip(),
        'user_agent': get_user_agent(),
        'details': details
    }
    
    security_logger.info(json.dumps(log_entry))

# Usage examples
log_security_event('login_success', user.id, {'method': 'password'})
log_security_event('login_failure', None, {'username': username, 'reason': 'invalid_password'})
log_security_event('api_key_created', user.id, {'key_id': key.id})
log_security_event('rate_limit_exceeded', user.id, {'endpoint': '/api/v1/search'})
```

**Anomaly Detection:**
```python
def detect_anomalies():
    """Detect suspicious activity patterns."""
    
    # Multiple failed login attempts
    failed_logins = get_failed_logins_last_hour()
    for ip, count in failed_logins.items():
        if count > 10:
            block_ip_temporarily(ip, duration_minutes=30)
            alert_security_team(f"Brute force attempt from {ip}")
    
    # Unusual API usage patterns
    high_volume_users = get_high_volume_api_users()
    for user_id, request_count in high_volume_users.items():
        if request_count > get_user_normal_usage(user_id) * 5:
            alert_security_team(f"Unusual API usage by user {user_id}")
```

### Security Monitoring

**Metrics to Monitor:**
- Failed authentication attempts
- Rate limit violations
- Unusual search patterns
- API response times and errors
- Database query performance
- System resource usage

**Alerting Rules:**
```python
# Prometheus alerting rules
ALERT_RULES = {
    'high_error_rate': {
        'condition': 'error_rate > 0.05',
        'duration': '5m',
        'severity': 'warning'
    },
    'authentication_failures': {
        'condition': 'auth_failures_per_minute > 50', 
        'duration': '2m',
        'severity': 'critical'
    },
    'database_connections': {
        'condition': 'db_connections > 80',
        'duration': '1m',
        'severity': 'warning'
    }
}
```

## Incident Response

### Security Incident Playbook

**1. Detection & Assessment**
- Monitor security alerts and logs
- Assess scope and impact
- Determine if incident is ongoing
- Classify severity level

**2. Containment**
- Block malicious IP addresses
- Disable compromised accounts
- Isolate affected systems
- Preserve evidence

**3. Investigation**
- Analyze logs and forensic data
- Identify attack vectors
- Determine data accessed
- Document timeline

**4. Recovery**
- Apply security patches
- Reset compromised credentials
- Restore from clean backups
- Update security controls

**5. Post-Incident**
- Conduct lessons learned review
- Update security procedures
- Improve monitoring and detection
- Notify stakeholders if required

### Emergency Procedures

**API Key Compromise:**
```python
def emergency_key_revocation(api_key: str):
    """Immediately revoke compromised API key."""
    # Disable key
    revoke_api_key(api_key)
    
    # Block associated requests
    block_requests_with_key(api_key)
    
    # Notify user
    user = get_user_by_api_key(api_key)
    send_security_alert(user.email, 'API key compromised')
    
    # Log incident
    log_security_event('api_key_emergency_revocation', user.id, {
        'key': api_key[:8] + '...',
        'reason': 'suspected_compromise'
    })
```

**Data Breach Response:**
```python
def data_breach_response(affected_users: list):
    """Handle potential data breach."""
    # Immediate containment
    enable_emergency_mode()
    
    # User notification
    for user in affected_users:
        force_password_reset(user.id)
        send_breach_notification(user.email)
    
    # Regulatory notification
    if len(affected_users) > BREACH_THRESHOLD:
        notify_regulators(affected_users)
    
    # Enhanced monitoring
    enable_enhanced_logging()
    increase_security_alerts()
```

## Compliance & Privacy

### GDPR Compliance

**Data Minimization:**
```python
# Only collect necessary data
class UserRegistration(BaseModel):
    username: str
    email: EmailStr
    password: str
    # Don't collect: real name, address, phone unless required

# Automatic data retention
def cleanup_old_data():
    # Delete search results older than 1 year
    old_searches = get_searches_older_than(days=365)
    for search in old_searches:
        delete_search_results(search.id)
```

**Right to be Forgotten:**
```python
async def delete_user_data(user_id: str):
    """Completely remove user data per GDPR Article 17."""
    # Delete user record
    await delete_user(user_id)
    
    # Delete all searches and results
    await delete_user_searches(user_id)
    
    # Delete from cache
    await clear_user_cache(user_id)
    
    # Delete from logs (where legally permissible)
    await anonymize_user_logs(user_id)
    
    # Confirm deletion
    log_security_event('gdpr_deletion_complete', user_id, {})
```

### Security Headers

**Content Security Policy:**
```python
CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "connect-src 'self' wss: ws:; "
    "font-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    
    response.headers["Content-Security-Policy"] = CSP_POLICY
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), location=()"
    
    return response
```

## Regular Security Tasks

### Daily
- [ ] Review security alerts and logs
- [ ] Monitor failed authentication attempts
- [ ] Check system resource usage
- [ ] Verify backup completion

### Weekly  
- [ ] Review access logs for anomalies
- [ ] Update threat intelligence feeds
- [ ] Test backup restoration procedures
- [ ] Review user access permissions

### Monthly
- [ ] Security patch updates
- [ ] Vulnerability scanning
- [ ] Access review and cleanup
- [ ] Security metrics reporting

### Quarterly
- [ ] Penetration testing
- [ ] Security architecture review
- [ ] Incident response plan testing
- [ ] Security training updates

## Security Tools & Resources

### Recommended Tools
- **SAST**: SonarQube, Bandit (Python), ESLint (JavaScript)
- **DAST**: OWASP ZAP, Burp Suite
- **Dependency Scanning**: Safety (Python), npm audit (Node.js)
- **Container Scanning**: Trivy, Clair
- **Secrets Detection**: GitLeaks, TruffleHog

### Security Resources
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [CIS Controls](https://www.cisecurity.org/controls/)
- [SANS Security Policies](https://www.sans.org/information-security-policy/)

Remember: Security is an ongoing process, not a one-time implementation. Regularly review and update these practices based on new threats and vulnerabilities.