# Quick GitHub Authentication Guide

## Step 1: Open your terminal

Open a new terminal window (not in Claude) and navigate to the project directory:

```bash
cd /home/tabs/Documents/reCONTACT
```

## Step 2: Run web authentication

```bash
gh auth login --web
```

This will:
1. Give you a one-time code (like XXXX-XXXX)
2. Ask you to press Enter to open github.com in your browser
3. Open your browser to https://github.com/login/device
4. Enter the code when prompted
5. Authorize GitHub CLI

## Step 3: Push the repository

Once authenticated, run:

```bash
gh repo create recontactical --public --description "Advanced OSINT contact discovery platform with AI-powered search aggregation" --source=. --push
```

## Alternative: If browser doesn't open

If the browser doesn't open automatically:
1. Copy the URL shown in the terminal
2. Open it manually in your browser
3. Enter the device code
4. Complete authorization

## Verify authentication

```bash
gh auth status
```

Should show:
```
✓ Logged in to github.com as YOUR_USERNAME
```