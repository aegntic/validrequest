# OSINT Integration Guide for recontactical Sprint 2

## Overview

This guide documents the successful integration of specialized OSINT tools into the reCONTACT platform. The integration includes three main components:

1. **TheHarvester Integration** - Email discovery and domain reconnaissance
2. **Sherlock Integration** - Social media username searches
3. **Email Permutation Engine** - Sophisticated email generation and validation

## Architecture

### Components

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│   OSINT Engine V2   │────▶│   TheHarvester      │────▶│   osint-tools       │
│                     │     │   Wrapper           │     │   Container         │
│   Aggregates and    │     └─────────────────────┘     │                     │
│   orchestrates all  │                                  │   - TheHarvester    │
│   OSINT sources     │     ┌─────────────────────┐     │   - Sherlock        │
│                     │────▶│   Sherlock          │────▶│   - DNS tools       │
│                     │     │   Wrapper           │     │   - Python libs     │
│                     │     └─────────────────────┘     └─────────────────────┘
│                     │
│                     │     ┌─────────────────────┐
│                     │────▶│   Email Permutator  │
└─────────────────────┘     │   Engine            │
                            └─────────────────────┘
```

### Docker Integration

The `osint-tools` container is added to the Docker Compose stack:

```yaml
osint-tools:
  build:
    context: ./osint-tools
    dockerfile: Dockerfile
  container_name: recontactical-osint-tools
  volumes:
    - ./osint-tools/scripts:/opt/osint-tools/scripts
    - osint_data:/opt/osint-tools/data
  environment:
    - PYTHONPATH=/opt/osint-tools
  networks:
    - recontactical-network
  restart: unless-stopped
  healthcheck:
    test: ["CMD", "/opt/osint-tools/healthcheck.sh"]
    interval: 30s
    timeout: 10s
    retries: 3
```

## Implementation Details

### 1. TheHarvester Integration (`theharvester.py`)

**Features:**
- Async subprocess execution with timeout protection
- Multiple data source support (16 free sources)
- Structured output parsing (JSON + stdout)
- Domain validation
- Email verification using DNS MX records
- Result aggregation from multiple sources

**Key Methods:**
- `run_harvester(domain, sources)` - Main entry point
- `_run_single_source(domain, source)` - Execute for one source
- `_parse_output(stdout, json_file)` - Parse results
- `verify_email_existence(email)` - Validate email via MX

**Supported Sources:**
- anubis, baidu, bing, certspotter, crtsh
- dnsdumpster, duckduckgo, hackertarget
- otx, rapiddns, sublist3r, threatcrowd
- threatminer, urlscan, virustotal, yahoo

### 2. Sherlock Integration (`sherlock.py`)

**Features:**
- Username validation and caching
- Platform categorization with confidence scoring
- Rate limiting protection
- Retry logic with exponential backoff
- Social profile aggregation
- Response time tracking

**Platform Categories:**
- **Professional** (0.9 confidence): LinkedIn, GitHub
- **Coding** (0.8-0.9): GitLab, Bitbucket, StackOverflow
- **Social** (0.6-0.7): Twitter, Instagram, Facebook, TikTok
- **Forums** (0.6-0.7): Reddit, HackerNews, Medium
- **Gaming** (0.5-0.6): Steam, Xbox, PlayStation, Twitch
- **Creative** (0.5-0.6): DeviantArt, Behance, Dribbble
- **Dating** (0.3): Tinder, Bumble
- **Other** (0.4): Default for unknown platforms

**Key Methods:**
- `search_username(username, sites)` - Main search method
- `_process_results(raw_results, username)` - Enhance results
- `_check_rate_limit()` - Prevent API abuse

### 3. Email Permutation Engine (`email_permutator.py`)

**Features:**
- 15+ email patterns with confidence scoring
- Company domain detection
- DNS MX record validation
- Disposable email filtering
- Custom rule support
- Pattern export/import

**Email Patterns (by confidence):**
- **High (0.8-0.9)**: first.last, firstlast, flast, first_only
- **Medium (0.5-0.7)**: last.first, f.last, first_last, first-last
- **Low (0.3-0.5)**: first.l, fl, last_only, first+year
- **Numbered (0.2-0.4)**: first1, first.last123

**Key Methods:**
- `generate_permutations(first, last, domain, company, year)` - Generate emails
- `validate_emails(emails)` - Validate via DNS
- `_get_company_domains(company)` - Derive domains from company name
- `check_email_breach(email)` - Placeholder for breach checking

## Usage Examples

### Basic Name Search
```python
from app.services.osint_engine_v2 import osint_engine_v2

result = await osint_engine_v2.aggregate_results(
    query="John Doe",
    deep_search=False
)
```

### Email Search with Validation
```python
result = await osint_engine_v2.aggregate_results(
    query="john.doe@example.com",
    deep_search=True
)

# Access validation results
validation = result["additional_info"]["email_validation"]
print(f"MX Valid: {validation['mx_valid']}")
print(f"Deliverable: {validation['deliverable']}")
```

### LinkedIn Profile Search
```python
result = await osint_engine_v2.aggregate_results(
    query="https://linkedin.com/in/john-doe-12345",
    deep_search=False
)
```

## Testing

### Unit Tests
Each component has comprehensive unit tests:
- `test_theharvester_integration.py` - 10+ test cases
- `test_sherlock_integration.py` - 12+ test cases  
- `test_email_permutator.py` - 15+ test cases

### Integration Testing
Use the provided test script:
```bash
cd backend
python scripts/test_osint_integration.py
```

## Security Considerations

1. **Subprocess Security**
   - All subprocess calls use explicit command lists (no shell=True)
   - Timeouts prevent hanging processes
   - Input validation prevents injection

2. **Rate Limiting**
   - Sherlock implements rate limiting (10 requests/minute)
   - TheHarvester limits concurrent sources
   - Caching reduces redundant queries

3. **Data Privacy**
   - No persistent storage of personal data
   - Redis cache expires after 1 hour
   - Email validation doesn't send actual emails

4. **Disposable Email Detection**
   - Filters out temporary email providers
   - Reduces false positives in results

## Performance Optimization

1. **Async Processing**
   - All OSINT sources queried concurrently
   - `asyncio.gather()` for parallel execution
   - Non-blocking I/O throughout

2. **Caching Strategy**
   - Sherlock: 1-hour TTL for username searches
   - Email Permutator: MX record caching
   - Company domain mapping cache

3. **Resource Management**
   - Limited concurrent searches
   - Timeout protection (30s default)
   - Result limits to prevent memory issues

## Deployment

### Docker Build
```bash
docker-compose build osint-tools
docker-compose up -d osint-tools
```

### Health Check
```bash
docker-compose exec osint-tools /opt/osint-tools/healthcheck.sh
```

### Logs
```bash
docker-compose logs -f osint-tools
docker-compose logs -f backend | grep -E "OSINT|Harvester|Sherlock"
```

## Future Enhancements

1. **Additional OSINT Sources**
   - Shodan integration for infrastructure data
   - Have I Been Pwned for breach checking
   - Hunter.io for professional emails

2. **Machine Learning**
   - Email pattern learning from successful validations
   - Social profile correlation confidence
   - Name-to-username prediction models

3. **API Integrations**
   - LinkedIn API for profile enrichment
   - Twitter API for verified accounts
   - GitHub API for developer profiles

4. **Performance**
   - Result streaming via WebSockets
   - Background job processing with Celery
   - Distributed caching with Redis Cluster

## Troubleshooting

### Common Issues

1. **TheHarvester Timeout**
   - Reduce number of sources
   - Increase timeout in wrapper
   - Check network connectivity

2. **Sherlock Rate Limiting**
   - Implement request queuing
   - Add proxy support
   - Increase rate limit window

3. **DNS Resolution Failures**
   - Verify DNS resolver configuration
   - Add fallback DNS servers
   - Implement retry logic

### Debug Mode
Enable detailed logging:
```python
import logging
logging.getLogger("app.services.osint_tools").setLevel(logging.DEBUG)
```

## Conclusion

The OSINT integration successfully enhances the reCONTACT platform with:
- Robust email discovery via TheHarvester
- Comprehensive social media searches via Sherlock
- Sophisticated email generation and validation
- Production-ready error handling and testing
- Scalable async architecture

All three agents have been deployed and integrated successfully, providing a powerful OSINT capability for the recontactical Sprint 2 objectives.