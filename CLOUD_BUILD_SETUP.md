# 🚀 VALID REQUEST - Cloud Build Trigger Setup

## Manual Configuration Steps

Go to: **https://console.cloud.google.com/cloudbuild/triggers**

### Step 1: Create Trigger
Click **"CREATE TRIGGER"** button

### Step 2: Basic Information
- **Name**: `validrequest-deploy`
- **Description**: `Deploy VALID REQUEST OSINT platform to validre.quest`
- **Region**: `us-central1`

### Step 3: Event Configuration
- **Event**: `Push to a branch`
- **Source**: Select your GitHub repository connection
- **Repository**: `reCONTACT` (or your repository name)
- **Branch**: `^main$`

### Step 4: Configuration
- **Type**: `Cloud Build configuration file (yaml or json)`
- **Location**: `Repository`
- **Cloud Build configuration file location**: `/cloudbuild.yaml`

### Step 5: Service Account
- **Service Account**: Use default Cloud Build service account

### Step 6: Environment Variables (Advanced Settings)
Add these variables:
```
DOMAIN=validre.quest
ENVIRONMENT=production
PROJECT_NAME=VALID REQUEST
```

### Step 7: Substitution Variables (Optional but Recommended)
```
_REGION=us-central1
_SERVICE_NAME=validrequest
```

## Ready to Execute!

Once you've filled in all the above values, you'll see a **"CREATE"** button.

**🔥 ALERT ME WHEN YOU'RE AT THE "CREATE" BUTTON AND I'LL CONFIRM FINAL SETTINGS!**

## What Happens After Clicking CREATE:
1. Cloud Build trigger is created
2. Automatic deployment starts
3. React frontend builds and integrates with backend
4. Backend deploys to Cloud Run
5. Custom domain `validre.quest` maps automatically
6. SSL certificates generate automatically

## Expected Timeline:
- **Setup**: 2 minutes
- **First Deploy**: 5-8 minutes
- **Domain Propagation**: 15-30 minutes

## Deployment URL:
**https://validre.quest** (will be live after DNS configuration)