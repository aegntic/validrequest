#!/bin/bash
# Healthcheck script for osint-tools container

# Check if TheHarvester is accessible
theHarvester -h > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "TheHarvester: OK"
else
    echo "TheHarvester: FAIL"
    exit 1
fi

# Check if Sherlock is accessible
sherlock --version > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "Sherlock: OK"
else
    echo "Sherlock: FAIL"
    exit 1
fi

# Check Python
python3 --version
if [ $? -eq 0 ]; then
    echo "Python: OK"
else
    echo "Python: FAIL"
    exit 1
fi

echo "All systems operational"
exit 0