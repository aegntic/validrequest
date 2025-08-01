#\!/bin/bash

# Quick Deploy VALID REQUEST using Cloud Build
# This script creates deployment instructions for Google Cloud Console

cat << 'INSTRUCTIONS'
🚀 VALID REQUEST - Cloud Build Deployment Instructions

Since we need Google Cloud Console authentication, please follow these steps:

1. Go to: https://console.cloud.google.com/cloudbuild/triggers

2. Click "CREATE TRIGGER" and use these settings:
   - Name: validrequest-deploy
   - Repository: Connect this GitHub repository 
   - Branch: ^main$
   - Configuration: Cloud Build configuration file
   - Location: /cloudbuild.yaml

3. Run the trigger to deploy VALID REQUEST to Cloud Run

4. After deployment, configure DNS in Porkbun:
   - A record: validre.quest → [Cloud Run IP]
   - CNAME: www.validre.quest → validre.quest

5. Update OAuth providers in Supabase:
   - Add validre.quest to authorized domains
   - Add https://validre.quest/auth/callback to redirect URIs

🌐 Expected deployment URL: https://validre.quest
📊 Monitor at: https://console.cloud.google.com/run

The cloudbuild.yaml is ready and will automatically:
- Build React frontend
- Deploy to Cloud Run
- Map custom domain
- Configure SSL certificates
INSTRUCTIONS
EOF < /dev/null
