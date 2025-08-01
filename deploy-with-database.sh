#!/bin/bash

# Deploy VALID REQUEST with Cloud SQL
# Complete production setup with database

set -e

PROJECT_ID=$(gcloud config get-value project)
REGION="us-central1"
DATABASE_INSTANCE="validrequest-db"
DATABASE_NAME="validrequest_production"

echo "🚀 Deploying VALID REQUEST with Cloud SQL..."

# 1. Create Cloud SQL instance
echo "Creating Cloud SQL PostgreSQL instance..."
gcloud sql instances create $DATABASE_INSTANCE \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=$REGION \
    --storage-type=SSD \
    --storage-size=20GB \
    --backup-start-time=03:00 \
    --enable-bin-log \
    --deletion-protection

# 2. Create database
echo "Creating database..."
gcloud sql databases create $DATABASE_NAME \
    --instance=$DATABASE_INSTANCE

# 3. Create database user
echo "Creating database user..."
gcloud sql users create validrequest \
    --instance=$DATABASE_INSTANCE \
    --password=$(openssl rand -base64 32)

# 4. Deploy application with database connection
echo "Deploying VALID REQUEST to Cloud Run..."
gcloud run deploy validrequest \
    --source . \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --add-cloudsql-instances $PROJECT_ID:$REGION:$DATABASE_INSTANCE \
    --set-env-vars="DATABASE_URL=postgresql://validrequest:[PASSWORD]@/validrequest_production?host=/cloudsql/$PROJECT_ID:$REGION:$DATABASE_INSTANCE" \
    --set-env-vars="DOMAIN=validre.quest" \
    --set-env-vars="ENVIRONMENT=production" \
    --memory=2Gi \
    --cpu=2 \
    --max-instances=10

# 5. Map custom domain
echo "Mapping custom domain..."
gcloud run domain-mappings create \
    --service validrequest \
    --domain validre.quest \
    --region $REGION

echo "✅ VALID REQUEST deployed successfully!"
echo "🌐 Visit: https://validre.quest"
echo "📊 Monitor: https://console.cloud.google.com/run/detail/$REGION/validrequest"