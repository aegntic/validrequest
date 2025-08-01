# VALID REQUEST Backup Service
# Automated backup system for PostgreSQL, Redis, and application data

FROM alpine:3.18

# Install required packages
RUN apk add --no-cache \
    postgresql-client \
    redis \
    aws-cli \
    curl \
    bash \
    coreutils \
    gzip \
    tar \
    pigz \
    rclone \
    rsync \
    s3fs-fuse \
    && rm -rf /var/cache/apk/*

# Install supercronic for cron jobs
ENV SUPERCRONIC_URL=https://github.com/aptible/supercronic/releases/download/v0.2.1/supercronic-linux-amd64 \
    SUPERCRONIC=supercronic-linux-amd64 \
    SUPERCRONIC_SHA1SUM=d7f4c0886eb85249ad05ed592902fa6865bb9d70

RUN curl -fsSLO "$SUPERCRONIC_URL" \
    && echo "${SUPERCRONIC_SHA1SUM}  ${SUPERCRONIC}" | sha1sum -c - \
    && chmod +x "$SUPERCRONIC" \
    && mv "$SUPERCRONIC" "/usr/local/bin/${SUPERCRONIC}" \
    && ln -s "/usr/local/bin/${SUPERCRONIC}" /usr/local/bin/supercronic

# Create backup user and directories
RUN addgroup -g 1001 backup && \
    adduser -D -u 1001 -G backup backup

# Create necessary directories
RUN mkdir -p /backup/postgres /backup/redis /backup/elasticsearch /backup/logs /backup/temp \
    && chown -R backup:backup /backup

# Copy backup scripts
COPY scripts/ /opt/backup/scripts/
COPY config/ /opt/backup/config/
COPY crontab /opt/backup/crontab

# Make scripts executable
RUN chmod +x /opt/backup/scripts/*.sh \
    && chown -R backup:backup /opt/backup

# Set working directory
WORKDIR /opt/backup

# Switch to backup user
USER backup

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD /opt/backup/scripts/health-check.sh

# Default command
CMD ["supercronic", "/opt/backup/crontab"]