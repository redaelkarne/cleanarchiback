"""Company logo use cases"""
from typing import List
from src.domain.entities import CompanyLogo
from src.domain.repositories import ICompanyLogoRepository
from src.domain.services import CompanyLogoService
from src.application.dtos import CompanyLogoCreateDTO, CompanyLogoResponseDTO


class AddCompanyLogoUseCase:
    """Use case to add a company logo"""
    
    def __init__(
        self,
        logo_repository: ICompanyLogoRepository,
        logo_api_service,  # External service interface
    ):
        self.logo_repository = logo_repository
        self.logo_api_service = logo_api_service
    
    async def execute(self, dto: CompanyLogoCreateDTO, user_id: int) -> CompanyLogoResponseDTO:
        """Add a new company logo"""
        # Check business rules
        current_count = await self.logo_repository.count(user_id)
        existing_logo = await self.logo_repository.get_by_company_name(dto.company_name, user_id)
        
        CompanyLogoService.validate_logo_addition(current_count, existing_logo)
        
        # Fetch logo URL from logo.dev API
        logo_url = await self.logo_api_service.get_logo_url(dto.company_name)
        
        # Create logo entity
        logo = CompanyLogo(
            user_id=user_id,
            company_name=dto.company_name,
            logo_url=logo_url
        )
        
        created_logo = await self.logo_repository.create(logo)
        
        return CompanyLogoResponseDTO(
            id=created_logo.id,
            user_id=created_logo.user_id,
            company_name=created_logo.company_name,
            logo_url=created_logo.logo_url,
            created_at=created_logo.created_at
        )


class GetAllLogosUseCase:
    """Use case to get all company logos"""
    
    def __init__(self, logo_repository: ICompanyLogoRepository):
        self.logo_repository = logo_repository
    
    async def execute(self, user_id: int) -> List[CompanyLogoResponseDTO]:
        """Get all company logos for a specific user"""
        logos = await self.logo_repository.get_all(user_id)
        
        return [
            CompanyLogoResponseDTO(
                id=logo.id,
                user_id=logo.user_id,
                company_name=logo.company_name,
                logo_url=logo.logo_url,
                created_at=logo.created_at
            )
            for logo in logos
        ]
