#!/bin/bash

# GitHub Authentication Methods

echo "Choose one of these authentication methods:"
echo ""
echo "METHOD 1: Web Browser Authentication"
echo "Run this command in your terminal:"
echo "gh auth login --web"
echo ""
echo "METHOD 2: Personal Access Token"
echo "1. Go to https://github.com/settings/tokens/new"
echo "2. Create a token with 'repo' scope"
echo "3. Run: echo 'YOUR_TOKEN' | gh auth login --with-token"
echo ""
echo "METHOD 3: Using environment variable"
echo "export GITHUB_TOKEN='your-personal-access-token'"
echo ""
echo "After authentication, create and push the repo:"
echo "gh repo create g00gle-me --public --description \"Advanced OSINT contact discovery platform with AI-powered search aggregation\" --source=. --push"