"""
TheHarvester integration for email discovery and domain reconnaissance.
"""
import asyncio
import json
import logging
import re
import subprocess
from typing import Dict, List, Optional, Any
from pathlib import Path
import tempfile
import aiofiles
from datetime import datetime

logger = logging.getLogger(__name__)


class TheHarvesterWrapper:
    """
    Wrapper for TheHarvester tool with async subprocess execution,
    timeout protection, and structured output parsing.
    """
    
    def __init__(self, timeout: int = 30, max_results: int = 500):
        self.timeout = timeout
        self.max_results = max_results
        self.harvester_path = "/opt/osint-tools/theHarvester/theHarvester.py"
        
        # Supported data sources (free APIs that don't require keys)
        self.sources = [
            "anubis",
            "baidu", 
            "bing",
            "certspotter",
            "crtsh",
            "dnsdumpster",
            "duckduckgo",
            "hackertarget",
            "otx",
            "rapiddns",
            "sublist3r",
            "threatcrowd",
            "threatminer",
            "urlscan",
            "virustotal",
            "yahoo"
        ]
        
    def validate_domain(self, domain: str) -> bool:
        """Validate domain format"""
        domain_pattern = re.compile(
            r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$'
        )
        return bool(domain_pattern.match(domain))
    
    async def run_harvester(self, domain: str, sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Run TheHarvester asynchronously with timeout protection.
        
        Args:
            domain: Target domain to search
            sources: List of data sources to use (default: all available)
            
        Returns:
            Dict containing emails, hosts, IPs, and metadata
        """
        if not self.validate_domain(domain):
            raise ValueError(f"Invalid domain format: {domain}")
            
        sources_to_use = sources if sources else self.sources[:5]  # Limit to 5 sources by default
        results = {
            "domain": domain,
            "emails": set(),
            "hosts": set(),
            "ips": set(),
            "urls": set(),
            "interesting_urls": set(),
            "sources_used": [],
            "sources_failed": [],
            "timestamp": datetime.utcnow().isoformat(),
            "execution_time": 0
        }
        
        start_time = asyncio.get_event_loop().time()
        
        # Run TheHarvester for each source
        tasks = []
        for source in sources_to_use:
            task = self._run_single_source(domain, source)
            tasks.append(task)
        
        # Gather results from all sources
        source_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Aggregate results
        for idx, result in enumerate(source_results):
            source = sources_to_use[idx]
            
            if isinstance(result, Exception):
                logger.warning(f"Source {source} failed: {str(result)}")
                results["sources_failed"].append(source)
                continue
                
            if result:
                results["sources_used"].append(source)
                results["emails"].update(result.get("emails", []))
                results["hosts"].update(result.get("hosts", []))
                results["ips"].update(result.get("ips", []))
                results["urls"].update(result.get("urls", []))
                
        # Convert sets to lists for JSON serialization
        results["emails"] = list(results["emails"])
        results["hosts"] = list(results["hosts"])
        results["ips"] = list(results["ips"])
        results["urls"] = list(results["urls"])
        results["interesting_urls"] = list(results["interesting_urls"])
        
        # Filter and validate emails
        results["emails"] = self._validate_emails(results["emails"], domain)
        
        # Calculate execution time
        results["execution_time"] = asyncio.get_event_loop().time() - start_time
        
        return results
    
    async def _run_single_source(self, domain: str, source: str) -> Dict[str, Any]:
        """Run TheHarvester for a single data source"""
        try:
            # Create temporary file for JSON output
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
                output_file = tmp.name
            
            # Build command
            cmd = [
                "python3",
                self.harvester_path,
                "-d", domain,
                "-b", source,
                "-l", str(self.max_results),
                "-f", output_file,
                "--virtual-host"
            ]
            
            # Run subprocess with timeout
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                raise TimeoutError(f"TheHarvester timed out for source: {source}")
            
            # Parse output
            result = await self._parse_output(stdout.decode(), output_file)
            
            # Clean up temp file
            Path(output_file).unlink(missing_ok=True)
            
            return result
            
        except Exception as e:
            logger.error(f"Error running TheHarvester with source {source}: {str(e)}")
            raise
    
    async def _parse_output(self, stdout: str, json_file: str) -> Dict[str, Any]:
        """Parse TheHarvester output from stdout and JSON file"""
        result = {
            "emails": set(),
            "hosts": set(),
            "ips": set(),
            "urls": set()
        }
        
        # Try to parse JSON output file first
        try:
            if Path(json_file).exists():
                async with aiofiles.open(json_file, 'r') as f:
                    content = await f.read()
                    json_data = json.loads(content)
                    
                    # Extract data from JSON
                    if isinstance(json_data, dict):
                        result["emails"].update(json_data.get("emails", []))
                        result["hosts"].update(json_data.get("hosts", []))
                        result["ips"].update(json_data.get("ips", []))
        except Exception as e:
            logger.warning(f"Failed to parse JSON output: {e}")
        
        # Parse stdout as fallback
        if stdout:
            # Extract emails
            email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
            emails = email_pattern.findall(stdout)
            result["emails"].update(emails)
            
            # Extract IPs
            ip_pattern = re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b')
            ips = ip_pattern.findall(stdout)
            result["ips"].update(ips)
            
            # Extract hosts/subdomains
            host_pattern = re.compile(r'([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})')
            hosts = host_pattern.findall(stdout)
            result["hosts"].update(hosts)
            
        return result
    
    def _validate_emails(self, emails: List[str], domain: str) -> List[str]:
        """Validate and filter email addresses"""
        validated = []
        
        for email in emails:
            # Basic email validation
            if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
                # Optionally filter by domain
                if domain in email or not domain:
                    validated.append(email.lower())
        
        return list(set(validated))  # Remove duplicates
    
    async def verify_email_existence(self, email: str) -> Dict[str, Any]:
        """
        Verify if an email address exists using DNS MX record checks.
        Note: This is not 100% accurate but provides a good indication.
        """
        try:
            domain = email.split('@')[1]
            
            # Check MX records
            cmd = ["nslookup", "-type=mx", domain]
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            mx_exists = "mail exchanger" in stdout.decode().lower()
            
            return {
                "email": email,
                "mx_exists": mx_exists,
                "domain": domain,
                "verified": mx_exists
            }
            
        except Exception as e:
            logger.error(f"Error verifying email {email}: {str(e)}")
            return {
                "email": email,
                "mx_exists": False,
                "error": str(e),
                "verified": False
            }


# Singleton instance
theharvester = TheHarvesterWrapper()