#!/usr/bin/env python3
"""Health check for OSINT tools container."""

import subprocess
import sys

def check_tool(command):
    """Check if a tool is available."""
    try:
        result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            shell=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False

def main():
    """Run health checks."""
    tools_ok = True
    
    # Check TheHarvester
    if not check_tool("theHarvester -h"):
        print("TheHarvester not available")
        tools_ok = False
    
    # Check Sherlock
    if not check_tool("sherlock --help"):
        print("Sherlock not available")
        tools_ok = False
    
    if tools_ok:
        print("All OSINT tools are healthy")
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()