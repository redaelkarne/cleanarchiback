"""Company logo endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.application.dtos import CompanyLogoCreateDTO, CompanyLogoResponseDTO
from src.application.use_cases.logo_use_cases import AddCompanyLogoUseCase, GetAllLogosUseCase
from src.infrastructure.database.repositories import CompanyLogoRepository
from src.infrastructure.external.logo_service import LogoDevService
from src.presentation.dependencies import get_db_session, get_current_user
from src.presentation.config import get_settings
from src.domain.exceptions import MaxLogoLimitException, DuplicateEntityException
from src.domain.entities import User


router = APIRouter(prefix="/logos", tags=["Company Logos"])


@router.post("", response_model=CompanyLogoResponseDTO, status_code=status.HTTP_201_CREATED)
async def add_logo(
    logo_data: CompanyLogoCreateDTO,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Add a new company logo
    
    Business rules:
    - Returns 201 if logo successfully added
    - Returns 409 if logo already exists
    - Returns 400 if 10 logos limit reached
    """
    settings = get_settings()
    logo_repository = CompanyLogoRepository(session)
    logo_service = LogoDevService(
        api_key=settings.logo_dev_api_key,
        default_size=settings.logo_dev_default_size
    )
    
    use_case = AddCompanyLogoUseCase(
        logo_repository=logo_repository,
        logo_api_service=logo_service
    )
    
    try:
        logo = await use_case.execute(logo_data, current_user.id)
        return logo
    except DuplicateEntityException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except MaxLogoLimitException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("", response_model=List[CompanyLogoResponseDTO])
async def get_all_logos(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get all company logos for current user
    """
    logo_repository = CompanyLogoRepository(session)
    use_case = GetAllLogosUseCase(logo_repository=logo_repository)
    
    logos = await use_case.execute(current_user.id)
    return logos


@router.get("/{logo_id}", response_model=CompanyLogoResponseDTO)
async def get_logo(
    logo_id: int,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific logo by ID
    """
    logo_repository = CompanyLogoRepository(session)
    logo = await logo_repository.get_by_id(logo_id)
    
    if not logo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Logo not found"
        )
    
    # Verify ownership
    if logo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this logo"
        )
    
    return CompanyLogoResponseDTO(
        id=logo.id,
        user_id=logo.user_id,
        company_name=logo.company_name,
        logo_url=logo.logo_url,
        created_at=logo.created_at
    )


@router.delete("/{logo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_logo(
    logo_id: int,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a company logo
    Note: This will also delete all tier list items using this logo
    """
    from src.infrastructure.database.repositories import TierListRepository
    
    logo_repository = CompanyLogoRepository(session)
    tier_list_repository = TierListRepository(session)
    
    logo = await logo_repository.get_by_id(logo_id)
    
    if not logo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Logo not found"
        )
    
    # Verify ownership
    if logo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this logo"
        )
    
    # Delete all tier list items that use this logo
    from sqlalchemy import delete
    from src.infrastructure.database.models import TierListItemModel
    await session.execute(
        delete(TierListItemModel).where(TierListItemModel.logo_id == logo_id)
    )
    await session.commit()
    
    # Now delete the logo
    await logo_repository.delete(logo_id)
    return None
