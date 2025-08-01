#!/bin/bash

# Rebrand RECONTACTICAL to recontactical by ae.ltd
# This script updates all references throughout the codebase

echo "=== Starting rebranding process: RECONTACTICAL → recontactical by ae.ltd ==="

# Function to perform case-sensitive replacements
replace_in_files() {
    local pattern="$1"
    local replacement="$2"
    local file_pattern="${3:-*}"
    
    echo "Replacing '$pattern' with '$replacement' in $file_pattern files..."
    
    # Find and replace in all matching files
    find . -type f -name "$file_pattern" \
        -not -path "./node_modules/*" \
        -not -path "./.git/*" \
        -not -path "./venv/*" \
        -not -path "./__pycache__/*" \
        -not -path "./backend/venv/*" \
        -not -path "./frontend/node_modules/*" \
        -not -path "./frontend/build/*" \
        -not -path "./postgres-data/*" \
        -not -path "./elasticsearch-data/*" \
        -not -path "./grafana-data/*" \
        -not -path "./prometheus-data/*" \
        -exec sed -i "s|$pattern|$replacement|g" {} \;
}

# 1. Update Docker-related files
echo "=== Updating Docker configurations ==="
replace_in_files "recontactical" "recontactical" "docker-compose*.yml"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "docker-compose*.yml"
replace_in_files "recontactical" "recontactical" "Dockerfile*"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "Dockerfile*"
replace_in_files "recontactical" "recontactical" ".env*"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" ".env*"

# 2. Update backend Python files
echo "=== Updating backend Python files ==="
replace_in_files "recontactical" "recontactical" "*.py"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.py"
replace_in_files "Rloveution" "Recontactical" "*.py"

# 3. Update frontend files
echo "=== Updating frontend files ==="
replace_in_files "recontactical" "recontactical" "*.tsx"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.tsx"
replace_in_files "Rloveution" "Recontactical" "*.tsx"
replace_in_files "recontactical" "recontactical" "*.ts"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.ts"
replace_in_files "recontactical" "recontactical" "*.jsx"
replace_in_files "recontactical" "recontactical" "*.js"
replace_in_files "recontactical" "recontactical" "*.json"

# 4. Update documentation
echo "=== Updating documentation ==="
replace_in_files "recontactical" "recontactical" "*.md"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.md"
replace_in_files "Rloveution" "Recontactical" "*.md"
replace_in_files "g00gle-me" "recontactical" "*.md"

# 5. Update configuration files
echo "=== Updating configuration files ==="
replace_in_files "recontactical" "recontactical" "*.yml"
replace_in_files "recontactical" "recontactical" "*.yaml"
replace_in_files "recontactical" "recontactical" "*.conf"
replace_in_files "recontactical" "recontactical" "*.ini"

# 6. Update SQL and database-related files
echo "=== Updating database files ==="
replace_in_files "recontactical" "recontactical" "*.sql"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.sql"

# 7. Update shell scripts
echo "=== Updating shell scripts ==="
replace_in_files "recontactical" "recontactical" "*.sh"
replace_in_files "RECONTACTICAL" "RECONTACTICAL" "*.sh"

# 8. Add branding attribution
echo "=== Adding ae.ltd branding ==="
# Update the project name with attribution
replace_in_files "recontactical" "recontactical by ae.ltd" "README.md"
replace_in_files "RECONTACTICAL" "RECONTACTICAL by ae.ltd" "README.md"

# 9. Rename main files if they exist
echo "=== Renaming main files ==="
if [ -f "recontactical-backend.py" ]; then
    mv recontactical-backend.py recontactical-backend.py
    echo "Renamed recontactical-backend.py to recontactical-backend.py"
fi

if [ -f "recontactical-frontend.tsx" ]; then
    mv recontactical-frontend.tsx recontactical-frontend.tsx
    echo "Renamed recontactical-frontend.tsx to recontactical-frontend.tsx"
fi

if [ -f "frontend/src/RloveolutionFrontend.tsx" ]; then
    mv frontend/src/RloveolutionFrontend.tsx frontend/src/RecontacticalFrontend.tsx
    echo "Renamed RloveolutionFrontend.tsx to RecontacticalFrontend.tsx"
fi

# 10. Update container names in docker-compose
echo "=== Updating Docker container names ==="
sed -i 's/container_name: recontactical-/container_name: recontactical-/g' docker-compose*.yml

# 11. Update database names
echo "=== Updating database names ==="
sed -i 's/POSTGRES_DB=recontactical/POSTGRES_DB=recontactical/g' .env*
sed -i 's/DATABASE_URL=.*recontactical/DATABASE_URL=postgresql:\/\/recontactical:password@postgres:5432\/recontactical/g' .env*

# 12. Create a branding file
echo "=== Creating branding file ==="
cat > BRANDING.md << 'EOF'
# recontactical by ae.ltd

This project is branded as **recontactical** by ae.ltd.

## About ae.ltd
ae.ltd is dedicated to creating innovative OSINT and contact discovery solutions.

## Project Attribution
- Project Name: recontactical
- Developed by: ae.ltd
- License: See LICENSE file

## Contact
For inquiries about recontactical, please contact ae.ltd.

EOF

echo "=== Rebranding complete! ==="
echo ""
echo "Summary of changes:"
echo "- All references to 'recontactical' have been changed to 'recontactical'"
echo "- Docker container names updated"
echo "- Database name updated" 
echo "- Documentation updated with 'by ae.ltd' attribution"
echo "- Created BRANDING.md file"
echo ""
echo "Next steps:"
echo "1. Review the changes with: git diff"
echo "2. Rebuild Docker containers: docker-compose down && docker-compose up -d --build"
echo "3. Update GitHub repository name to 'recontactical'"
echo "4. Commit changes: git add -A && git commit -m 'Rebrand to recontactical by ae.ltd'"
echo "5. Push to new repository: git remote set-url origin https://github.com/aegntic/recontactical.git && git push"