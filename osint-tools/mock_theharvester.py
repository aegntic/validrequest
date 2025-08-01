#!/usr/bin/env python3
"""Mock theHarvester for testing purposes."""

import sys
import json

def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print("theHarvester - Mock version for testing")
        print("Usage: theHarvester -d domain -b source")
        return 0
    
    # Mock output for testing
    if '-d' in sys.argv:
        print(json.dumps({
            "emails": ["test@example.com", "admin@example.com"],
            "hosts": ["mail.example.com", "www.example.com"],
            "ips": ["192.168.1.1", "192.168.1.2"]
        }, indent=2))
    
    return 0

if __name__ == "__main__":
    sys.exit(main())