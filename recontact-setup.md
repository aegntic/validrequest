# reCONTACT Setup & Installation Guide

## Overview
reCONTACT is an advanced OSINT contact discovery platform that aggregates information from minimal inputs (name, email, phone, or LinkedIn URL) and outputs both structured JSON and human-readable table formats with a sleek dark mode interface.

## Prerequisites
- Docker & Docker Compose
- Git
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- 8GB RAM minimum
- 20GB free disk space

## Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/recontactical-remix.git
cd recontactical-remix
```

### 2. Project Structure
```
recontactical-remix/
├── backend/
│   ├── main.py              # FastAPI backend
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   └── App.js          # React frontend
│   ├── package.json
│   └── Dockerfile
├── osint-tools/
│   ├── Dockerfile
│   └── requirements.txt
├── nginx/
│   └── nginx.conf
├── monitoring/
│   ├── prometheus.yml
│   └── grafana/
├── docker-compose.yml
└── .env.example
```

### 3. Environment Configuration
```bash
cp .env.example .env
```

Edit `.env` file:
```env
# Database
POSTGRES_PASSWORD=your_secure_password_here

# Grafana
GRAFANA_PASSWORD=your_grafana_password

# API Keys (optional for enhanced features)
OPENROUTER_API_KEY=your_api_key_here
```

### 4. OSINT Tools Dockerfile
Create `osint-tools/Dockerfile`:
```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    dnsutils \
    whois \
    nmap \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install OSINT tools
RUN pip install --no-cache-dir \
    theHarvester \
    sherlock-project \
    holehe \
    phoneinfoga \
    socialscan \
    maigret

# Install Photon
RUN git clone https://github.com/s0md3v/Photon.git /opt/photon && \
    pip install -r /opt/photon/requirements.txt

# Install SpiderFoot
RUN git clone https://github.com/smicallef/spiderfoot.git /opt/spiderfoot && \
    pip install -r /opt/spiderfoot/requirements.txt

# Create working directory
WORKDIR /app

# Copy additional scripts
COPY scripts/ /app/scripts/

# Set permissions
RUN chmod +x /app/scripts/*

CMD ["python", "-m", "http.server", "8080"]
```

### 5. Backend Requirements
Create `backend/requirements.txt`:
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
redis==5.0.1
aiohttp==3.9.1
python-multipart==0.0.6
email-validator==2.1.0
dnspython==2.4.2
asyncpg==0.29.0
sqlalchemy==2.0.23
alembic==1.12.1
celery==5.3.4
websockets==12.0
httpx==0.25.2
beautifulsoup4==4.12.2
lxml==4.9.3
```

### 6. Backend Dockerfile
Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 7. Frontend Setup
Create `frontend/package.json`:
```json
{
  "name": "recontactical-remix-frontend",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.294.0",
    "axios": "^1.6.2",
    "tailwindcss": "^3.3.6",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "devDependencies": {
    "react-scripts": "5.0.1",
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17"
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }
}
```

### 8. Frontend Dockerfile
Create `frontend/Dockerfile`:
```dockerfile
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Expose port
EXPOSE 3000

# Start the application
CMD ["npm", "start"]
```

### 9. Nginx Configuration
Create `nginx/nginx.conf`:
```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name localhost;

        # API routes
        location /api/ {
            rewrite ^/api/(.*) /$1 break;
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        }

        # WebSocket support
        location /ws/ {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

### 10. Launch the Application
```bash
# Build and start all services
docker-compose up -d --build

# Check service status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Accessing the Application

- **Frontend**: http://localhost:3000 (or http://localhost via Nginx)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/your_password)
- **ElasticSearch**: http://localhost:9200

## Usage Guide

### Basic Search
1. Open the web interface at http://localhost:3000
2. Enter one of the following:
   - Full name: "John Doe"
   - Email: "john.doe@example.com"
   - Phone: "+1-555-123-4567"
   - LinkedIn URL: "https://linkedin.com/in/johndoe"
3. Click "Search" to get results
4. Toggle between Table and JSON views
5. Export results as JSON file

### Deep Search
Enable "Deep Search" for more comprehensive results:
- Searches additional OSINT sources
- Takes 30-60 seconds
- Provides social media profiles
- Attempts email permutation discovery

### API Usage
```bash
# Basic search
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john.doe@example.com", "deep_search": false}'

# Bulk search
curl -X POST http://localhost:8000/bulk-search \
  -H "Content-Type: application/json" \
  -d '{"queries": ["John Doe", "jane.smith@example.com"], "deep_search": true}'
```

## Development

### Local Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Local Frontend Development
```bash
cd frontend
npm install
npm start
```

### Adding New OSINT Sources
1. Add tool to `osint-tools/Dockerfile`
2. Create integration in `backend/main.py`
3. Update the `OSINTEngine` class
4. Add UI elements if needed

## Troubleshooting

### Common Issues

1. **Port conflicts**
   ```bash
   # Check ports
   netstat -tuln | grep -E '3000|8000|5432|6379'
   
   # Change ports in docker-compose.yml if needed
   ```

2. **OSINT tools not working**
   ```bash
   # Check OSINT container
   docker-compose logs osint-tools
   
   # Rebuild container
   docker-compose build --no-cache osint-tools
   ```

3. **Database connection issues**
   ```bash
   # Check PostgreSQL
   docker-compose exec postgres pg_isready
   
   # Reset database
   docker-compose down -v
   docker-compose up -d postgres
   ```

## Security Considerations

1. **API Rate Limiting**: Implement rate limiting for production
2. **Authentication**: Add JWT authentication for production
3. **Data Privacy**: Comply with GDPR/CCPA
4. **SSL/TLS**: Use Let's Encrypt for HTTPS in production
5. **Input Validation**: All inputs are validated and sanitized

## Performance Optimization

1. **Caching**: Redis caches results for 1 hour
2. **Async Operations**: All OSINT tools run asynchronously
3. **Database Indexing**: Add indexes for frequently queried fields
4. **CDN**: Use CloudFlare for static assets in production

## License
MIT License - See LICENSE file for details

## Contributing
1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## Support
- GitHub Issues: https://github.com/yourusername/recontactical-remix/issues
- Email: support@recontactical-remix.io