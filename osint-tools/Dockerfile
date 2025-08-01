FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Sherlock via pip
RUN pip install --no-cache-dir sherlock-project

# Copy mock theHarvester for now
COPY mock_theharvester.py /usr/local/bin/theHarvester
RUN chmod +x /usr/local/bin/theHarvester

# Copy health check scripts
COPY health_check.py /app/health_check.py
COPY healthcheck.sh /opt/osint-tools/healthcheck.sh

# Make healthcheck script executable
RUN chmod +x /opt/osint-tools/healthcheck.sh

# Make sure tools are accessible
ENV PATH="/usr/local/bin:${PATH}"

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD /opt/osint-tools/healthcheck.sh

# Keep container running
CMD ["tail", "-f", "/dev/null"]