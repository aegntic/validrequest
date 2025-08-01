"""
Email Permutation Engine for generating and validating email addresses.
"""
import asyncio
import re
import json
import logging
from typing import List, Dict, Set, Optional, Tuple, Any
from dataclasses import dataclass
from pathlib import Path
import dns.resolver
import aiohttp
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)


@dataclass
class EmailPermutation:
    """Data class for email permutation results"""
    email: str
    pattern: str
    confidence: float
    mx_valid: Optional[bool] = None
    deliverable: Optional[bool] = None
    domain_info: Optional[Dict[str, Any]] = None


class EmailPermutationEngine:
    """
    Sophisticated email permutation generator with validation capabilities.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.patterns = self._load_patterns()
        self.common_domains = self._load_common_domains()
        self.company_domains = {}  # Cache for company domain mappings
        self.mx_cache = {}  # Cache for MX record lookups
        self.disposable_domains = self._load_disposable_domains()
        
    def _load_patterns(self) -> List[Dict[str, Any]]:
        """Load email patterns with confidence scores"""
        default_patterns = [
            # High confidence patterns (0.8-0.9)
            {"pattern": "{first}.{last}@{domain}", "confidence": 0.9, "name": "first.last"},
            {"pattern": "{first}{last}@{domain}", "confidence": 0.8, "name": "firstlast"},
            {"pattern": "{f}{last}@{domain}", "confidence": 0.8, "name": "flast"},
            {"pattern": "{first}@{domain}", "confidence": 0.7, "name": "first_only"},
            
            # Medium confidence patterns (0.5-0.7)
            {"pattern": "{last}.{first}@{domain}", "confidence": 0.6, "name": "last.first"},
            {"pattern": "{f}.{last}@{domain}", "confidence": 0.7, "name": "f.last"},
            {"pattern": "{first}_{last}@{domain}", "confidence": 0.6, "name": "first_last"},
            {"pattern": "{first}-{last}@{domain}", "confidence": 0.6, "name": "first-last"},
            {"pattern": "{l}{first}@{domain}", "confidence": 0.5, "name": "lfirst"},
            
            # Low confidence patterns (0.3-0.5)
            {"pattern": "{first}.{l}@{domain}", "confidence": 0.4, "name": "first.l"},
            {"pattern": "{f}{l}@{domain}", "confidence": 0.3, "name": "fl"},
            {"pattern": "{last}@{domain}", "confidence": 0.4, "name": "last_only"},
            {"pattern": "{first}{year}@{domain}", "confidence": 0.3, "name": "first_year"},
            {"pattern": "{first}.{last}{year}@{domain}", "confidence": 0.4, "name": "first.last_year"},
            
            # Numbered patterns (0.2-0.4)
            {"pattern": "{first}{number}@{domain}", "confidence": 0.3, "name": "first_number"},
            {"pattern": "{first}.{last}{number}@{domain}", "confidence": 0.4, "name": "first.last_number"},
        ]
        
        # Load custom patterns from config if available
        if self.config_path and Path(self.config_path).exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    custom_patterns = config.get("patterns", [])
                    return custom_patterns + default_patterns
            except Exception as e:
                logger.warning(f"Failed to load custom patterns: {e}")
        
        return default_patterns
    
    def _load_common_domains(self) -> List[str]:
        """Load common email domains"""
        return [
            # Personal email providers
            "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
            "aol.com", "icloud.com", "protonmail.com", "mail.com",
            "ymail.com", "live.com", "msn.com", "me.com",
            
            # Regional providers
            "qq.com", "163.com", "126.com",  # China
            "mail.ru", "yandex.ru",  # Russia
            "gmx.de", "web.de",  # Germany
            "orange.fr", "wanadoo.fr",  # France
            "libero.it", "virgilio.it",  # Italy
            "rediffmail.com",  # India
            "naver.com", "hanmail.net",  # Korea
        ]
    
    def _load_disposable_domains(self) -> Set[str]:
        """Load list of disposable email domains to filter out"""
        # This is a small sample - in production, load from a comprehensive list
        return {
            "tempmail.com", "throwaway.email", "guerrillamail.com",
            "10minutemail.com", "mailinator.com", "yopmail.com",
            "trashmail.com", "getnada.com", "temp-mail.org"
        }
    
    async def generate_permutations(
        self,
        first_name: str,
        last_name: str,
        domain: Optional[str] = None,
        company: Optional[str] = None,
        year: Optional[int] = None,
        custom_rules: Optional[Dict[str, Any]] = None
    ) -> List[EmailPermutation]:
        """
        Generate email permutations based on name and optional parameters.
        
        Args:
            first_name: Person's first name
            last_name: Person's last name
            domain: Specific domain to use
            company: Company name to derive domain from
            year: Year for patterns (e.g., graduation year)
            custom_rules: Custom generation rules
            
        Returns:
            List of EmailPermutation objects
        """
        # Normalize inputs
        first = first_name.lower().strip()
        last = last_name.lower().strip()
        f = first[0] if first else ""
        l = last[0] if last else ""
        
        # Determine domains to use
        domains = await self._determine_domains(domain, company, first, last)
        
        # Generate permutations
        permutations = []
        numbers = ["", "1", "2", "123", "007", "99"]  # Common number suffixes
        years = [str(year)[-2:], str(year)] if year else [""]
        
        for dom in domains:
            # Skip disposable domains
            if dom in self.disposable_domains:
                continue
                
            for pattern_info in self.patterns:
                pattern = pattern_info["pattern"]
                confidence = pattern_info["confidence"]
                pattern_name = pattern_info["name"]
                
                # Apply custom rules if provided
                if custom_rules:
                    confidence *= custom_rules.get("confidence_multiplier", 1.0)
                
                try:
                    # Generate base email
                    email = pattern.format(
                        first=first, last=last, f=f, l=l,
                        domain=dom, number="", year=""
                    )
                    
                    # Check if pattern uses number or year
                    if "{number}" in pattern:
                        for num in numbers:
                            if num:  # Skip empty string for number patterns
                                email = pattern.format(
                                    first=first, last=last, f=f, l=l,
                                    domain=dom, number=num, year=""
                                )
                                permutations.append(EmailPermutation(
                                    email=email,
                                    pattern=pattern_name + f"_{num}",
                                    confidence=confidence * 0.8  # Lower confidence for numbers
                                ))
                    elif "{year}" in pattern and years[0]:
                        for yr in years:
                            if yr:
                                email = pattern.format(
                                    first=first, last=last, f=f, l=l,
                                    domain=dom, number="", year=yr
                                )
                                permutations.append(EmailPermutation(
                                    email=email,
                                    pattern=pattern_name + f"_{yr}",
                                    confidence=confidence * 0.7  # Lower confidence for years
                                ))
                    else:
                        permutations.append(EmailPermutation(
                            email=email,
                            pattern=pattern_name,
                            confidence=confidence
                        ))
                        
                except Exception as e:
                    logger.debug(f"Failed to generate pattern {pattern}: {e}")
        
        # Remove duplicates while preserving highest confidence
        unique_emails = {}
        for perm in permutations:
            if perm.email not in unique_emails or perm.confidence > unique_emails[perm.email].confidence:
                unique_emails[perm.email] = perm
        
        # Sort by confidence
        sorted_perms = sorted(unique_emails.values(), key=lambda x: x.confidence, reverse=True)
        
        # Limit results
        max_results = custom_rules.get("max_results", 50) if custom_rules else 50
        return sorted_perms[:max_results]
    
    async def _determine_domains(
        self,
        domain: Optional[str],
        company: Optional[str],
        first_name: str,
        last_name: str
    ) -> List[str]:
        """Determine which domains to use for permutation"""
        domains = []
        
        # Use specific domain if provided
        if domain:
            domains.append(domain)
            # Also try to find company variations
            if company:
                company_domains = await self._get_company_domains(company)
                domains.extend(company_domains)
        
        # Derive domain from company name
        elif company:
            company_domains = await self._get_company_domains(company)
            domains.extend(company_domains)
        
        # Use common domains as fallback
        else:
            # Only use top personal email providers
            domains.extend(self.common_domains[:5])
        
        return list(set(domains))  # Remove duplicates
    
    async def _get_company_domains(self, company: str) -> List[str]:
        """Get possible domains for a company"""
        # Check cache
        cache_key = company.lower()
        if cache_key in self.company_domains:
            return self.company_domains[cache_key]
        
        domains = []
        company_clean = re.sub(r'[^\w\s-]', '', company.lower())
        company_parts = company_clean.split()
        
        # Common patterns
        patterns = [
            # Full company name
            company_clean.replace(' ', ''),
            company_clean.replace(' ', '-'),
            
            # Acronym
            ''.join(part[0] for part in company_parts if part),
            
            # First word only
            company_parts[0] if company_parts else company_clean,
            
            # Remove common suffixes
            company_clean.replace(' inc', '').replace(' corp', '').replace(' llc', '').replace(' ltd', '')
        ]
        
        # Common TLDs
        tlds = ['.com', '.net', '.org', '.io', '.co']
        
        for pattern in patterns:
            if pattern and len(pattern) > 2:
                for tld in tlds:
                    domain = pattern + tld
                    # Validate domain format
                    if self._is_valid_domain_format(domain):
                        domains.append(domain)
        
        # Cache results
        self.company_domains[cache_key] = domains[:10]  # Limit cached results
        
        return domains[:10]
    
    def _is_valid_domain_format(self, domain: str) -> bool:
        """Check if domain has valid format"""
        pattern = re.compile(
            r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$'
        )
        return bool(pattern.match(domain))
    
    async def validate_emails(self, emails: List[str]) -> List[EmailPermutation]:
        """
        Validate a list of email addresses using DNS MX records.
        
        Args:
            emails: List of email addresses to validate
            
        Returns:
            List of EmailPermutation objects with validation results
        """
        tasks = []
        for email in emails:
            task = self._validate_single_email(email)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        validated = []
        for email, result in zip(emails, results):
            if isinstance(result, Exception):
                logger.warning(f"Validation failed for {email}: {result}")
                validated.append(EmailPermutation(
                    email=email,
                    pattern="unknown",
                    confidence=0.0,
                    mx_valid=False,
                    deliverable=False
                ))
            else:
                validated.append(result)
        
        return validated
    
    async def _validate_single_email(self, email: str) -> EmailPermutation:
        """Validate a single email address"""
        try:
            # Extract domain
            domain = email.split('@')[1]
            
            # Check MX records
            mx_valid = await self._check_mx_records(domain)
            
            # Basic deliverability check (without actually sending email)
            deliverable = mx_valid and domain not in self.disposable_domains
            
            # Calculate confidence based on validation
            confidence = 0.0
            if mx_valid:
                confidence += 0.5
            if deliverable:
                confidence += 0.3
            if not any(d in domain for d in self.disposable_domains):
                confidence += 0.2
            
            return EmailPermutation(
                email=email,
                pattern="validated",
                confidence=min(confidence, 1.0),
                mx_valid=mx_valid,
                deliverable=deliverable,
                domain_info={
                    "domain": domain,
                    "disposable": domain in self.disposable_domains
                }
            )
            
        except Exception as e:
            logger.error(f"Error validating {email}: {e}")
            return EmailPermutation(
                email=email,
                pattern="error",
                confidence=0.0,
                mx_valid=False,
                deliverable=False
            )
    
    async def _check_mx_records(self, domain: str) -> bool:
        """Check if domain has valid MX records"""
        # Check cache
        if domain in self.mx_cache:
            return self.mx_cache[domain]
        
        try:
            # Use asyncio-compatible DNS resolution
            loop = asyncio.get_event_loop()
            mx_records = await loop.run_in_executor(
                None,
                lambda: dns.resolver.resolve(domain, 'MX')
            )
            
            has_mx = len(list(mx_records)) > 0
            self.mx_cache[domain] = has_mx
            return has_mx
            
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, Exception):
            self.mx_cache[domain] = False
            return False
    
    async def check_email_breach(self, email: str) -> Dict[str, Any]:
        """
        Check if email has been involved in any data breaches.
        This is a placeholder - in production, integrate with HaveIBeenPwned API.
        """
        # Generate a hash for privacy
        email_hash = hashlib.sha1(email.encode()).hexdigest()
        
        return {
            "email": email,
            "breached": False,
            "breach_count": 0,
            "note": "Breach checking requires API integration",
            "hash": email_hash
        }
    
    def export_patterns(self, output_path: str) -> None:
        """Export current patterns to a configuration file"""
        config = {
            "patterns": self.patterns,
            "common_domains": self.common_domains,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Exported {len(self.patterns)} patterns to {output_path}")


# Singleton instance
email_permutator = EmailPermutationEngine()