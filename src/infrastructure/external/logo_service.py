"""Logo.dev API service"""
import httpx
from typing import Optional


class LogoDevService:
    """Service to fetch company logos from logo.dev API"""
    
    def __init__(self, api_key: str, default_size: int = 400):
        self.api_key = api_key
        self.default_size = default_size
        self.base_url = "https://img.logo.dev"
    
    async def get_logo_url(self, company_name: str, size: Optional[int] = None) -> str:
        """
        Get logo URL for a company
        
        Args:
            company_name: Name or domain of the company
            size: Size of the logo in pixels (width)
        
        Returns:
            URL of the logo
        """
        # Extract domain from company name or use directly
        domain = self._extract_domain(company_name)
        
        # Return Logo.dev URL directly (verification happens client-side)
        logo_size = size or self.default_size
        logo_url = f"{self.base_url}/{domain}?token={self.api_key}&size={logo_size}"
        
        # Return the URL without server-side verification
        # Logo.dev will return placeholder or 404 if logo doesn't exist
        return logo_url
    
    def _extract_domain(self, company_name: str) -> str:
        """
        Extract domain from company name
        Examples:
        - "Google" -> "google.com"
        - "google.com" -> "google.com"
        - "Microsoft Corporation" -> "microsoft.com"
        """
        # Remove common suffixes
        name = company_name.lower().strip()
        suffixes = [' inc', ' corporation', ' corp', ' ltd', ' limited', ' llc']
        for suffix in suffixes:
            name = name.replace(suffix, '')
        
        name = name.strip()
        
        # If already a domain, return it
        if '.' in name:
            return name
        
        # Otherwise, assume .com
        return f"{name}.com"
