<p align="center">
  <img src="assets/cover-16x9.jpg" alt="validrequest — OSINT Contact Discovery Platform" width="100%" />
</p>

# VALID REQUEST
### reCONTACT // reCONNECT
**Advanced OSINT Contact Discovery Platform by ae.ltd**
*Deploy at: validre.quest*

## Overview

VALID REQUEST is a sophisticated enterprise-grade OSINT platform that aggregates contact information from minimal inputs (name, email, phone, or LinkedIn URL) and provides structured output in both JSON and human-readable formats. The platform combines the power of reCONTACT and reCONNECT methodologies to deliver comprehensive intelligence gathering capabilities.

## Features

- 🔍 **Multi-Source OSINT**: Aggregates data from multiple sources
- 🚀 **Fast Caching**: Redis-based caching with 1-hour TTL
- 🌐 **RESTful API**: Well-documented API endpoints
- 🔄 **Real-time Updates**: WebSocket support for live search progress
- 📊 **Confidence Scoring**: Intelligent scoring based on data completeness
- 🌙 **Dark Mode UI**: Modern React interface with dark theme
- 📈 **Monitoring**: Built-in Prometheus & Grafana dashboards
- 🎥 **AI Documentation**: Built with DailyDoco Pro for comprehensive video guides

## Tech Stack

- **Backend**: Python FastAPI with async processing
- **Frontend**: React TypeScript with Tailwind CSS
- **Database**: PostgreSQL
- **Cache**: Redis
- **Search**: ElasticSearch
- **Monitoring**: Prometheus + Grafana
- **Container**: Docker & Docker Compose

## Quick Start

1. Clone the repository:
```bash
git clone https://github.com/aegntic/validrequest.git
cd validrequest
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Start services:
```bash
docker-compose up -d
```

4. Access the platform:
- Frontend: http://localhost
- API Docs: http://localhost:8000/docs
- Grafana: http://localhost:3002 (admin/admin)

## API Usage

### Basic Search
```bash
curl -X POST http://localhost/api/v1/public/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john.doe@example.com", "deep_search": false}'
```

### Bulk Search
```bash
curl -X POST http://localhost/api/v1/public/bulk-search \
  -H "Content-Type: application/json" \
  -d '{"queries": ["John Doe", "jane@example.com"], "deep_search": true}'
```

## Development

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm start
```

## Architecture

The platform uses a microservices architecture with:
- Async OSINT processing for parallel data collection
- Redis caching to prevent duplicate searches
- WebSocket connections for real-time updates
- Nginx reverse proxy for frontend serving

## Documentation with DailyDoco

This project was documented using [DailyDoco Pro](https://dailydoco.com), an AI-powered documentation platform that provides:

### 📊 Project Analysis
- **Automatic Tech Stack Detection**: Identified all technologies and dependencies
- **Complexity Analysis**: Analyzed code patterns and suggested documentation priorities
- **Architecture Insights**: Generated visual representations of the system design

### 🎥 Video Documentation
- **Intelligent Capture**: AI-powered screen recording with automatic moment detection
- **Test Audience Simulation**: 50+ AI personas reviewed the documentation for clarity
- **Optimized Tutorials**: Generated concise video guides for key features

### 📚 Available Documentation
1. **[Quick Start Video Guide](docs/videos/quick-start.md)** - 5 min setup and first search
2. **[API Walkthrough](docs/videos/api-tutorial.md)** - Complete API endpoint documentation
3. **[Architecture Deep Dive](docs/videos/architecture.md)** - System design explanation
4. **[Adding OSINT Sources](docs/videos/adding-sources.md)** - Extend the platform
5. **[Production Deployment](docs/videos/deployment.md)** - Deploy to production

### 🚀 Using DailyDoco with This Project

```bash
# Analyze the project structure
dailydoco analyze --path ./recontactical by ae.ltd

# Generate documentation videos
dailydoco capture --project ./recontactical by ae.ltd --template tutorial

# Run AI test audience
dailydoco test-audience --video output.mp4 --personas 50
```

For detailed DailyDoco integration instructions, see [docs/DAILYDOCO-INTEGRATION.md](docs/DAILYDOCO-INTEGRATION.md).

## Security

- Input validation prevents command injection
- OSINT tools run in isolated containers
- 30-second timeouts on subprocess calls
- Anonymized logging with no PII storage

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This tool is for educational and legitimate OSINT purposes only. Users are responsible for complying with all applicable laws and regulations regarding data collection and privacy.
