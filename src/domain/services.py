"""Domain services"""
from src.domain.entities import CompanyLogo
from src.domain.exceptions import MaxLogoLimitException, DuplicateEntityException


class CompanyLogoService:
    """Domain service for company logo business rules"""
    
    MAX_LOGOS = 10
    
    @staticmethod
    def validate_logo_addition(current_count: int, existing_logo: CompanyLogo = None) -> None:
        """
        Validate if a new logo can be added
        
        Rules:
        - Cannot add more than 10 logos
        - Cannot add duplicate logos
        """
        if existing_logo:
            raise DuplicateEntityException(f"Logo for company '{existing_logo.company_name}' already exists")
        
        if current_count >= CompanyLogoService.MAX_LOGOS:
            raise MaxLogoLimitException()
