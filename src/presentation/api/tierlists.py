"""Tier list endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos import (
    TierListResponseDTO,
    TierListItemCreateDTO,
    TierListItemUpdateDTO,
    TierListItemResponseDTO
)
from src.application.use_cases.tierlist_use_cases import (
    GetOrCreateTierListUseCase,
    AddTierListItemUseCase,
    UpdateTierListItemUseCase
)
from src.infrastructure.database.repositories import TierListRepository, CompanyLogoRepository
from src.presentation.dependencies import get_db_session, get_current_user
from src.domain.exceptions import EntityNotFoundException, PaymentRequiredException
from src.domain.entities import User


router = APIRouter(prefix="/tierlists", tags=["Tier Lists"])


@router.get("/me", response_model=TierListResponseDTO)
async def get_my_tierlist(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get or create current user's tier list
    """
    tier_list_repository = TierListRepository(session)
    logo_repository = CompanyLogoRepository(session)
    
    use_case = GetOrCreateTierListUseCase(
        tier_list_repository=tier_list_repository,
        logo_repository=logo_repository
    )
    
    tier_list = await use_case.execute(current_user.id)
    return tier_list


@router.post("/me/items", response_model=TierListItemResponseDTO, status_code=status.HTTP_201_CREATED)
async def add_item_to_tierlist(
    item_data: TierListItemCreateDTO,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Add an item to the tier list
    
    Note: Requires payment to be completed first (bonus requirement)
    """
    tier_list_repository = TierListRepository(session)
    
    # Get user's tier list
    tier_list = await tier_list_repository.get_by_user_id(current_user.id)
    if not tier_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tier list not found"
        )
    
    use_case = AddTierListItemUseCase(tier_list_repository=tier_list_repository)
    
    try:
        item = await use_case.execute(tier_list.id, current_user.id, item_data)
        return item
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except PaymentRequiredException as e:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=str(e)
        )


@router.put("/me/items/{item_id}", response_model=TierListItemResponseDTO)
async def update_tierlist_item(
    item_id: int,
    item_data: TierListItemUpdateDTO,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Update tier list item (change category or position)
    """
    tier_list_repository = TierListRepository(session)
    use_case = UpdateTierListItemUseCase(tier_list_repository=tier_list_repository)
    
    try:
        item = await use_case.execute(item_id, current_user.id, item_data)
        return item
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/me/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tierlist_item(
    item_id: int,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Delete an item from the tier list
    """
    tier_list_repository = TierListRepository(session)
    
    # Get the item to verify ownership
    item = await tier_list_repository.get_item_by_id(item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Get tier list to verify ownership
    tier_list = await tier_list_repository.get_by_id(item.tier_list_id)
    if not tier_list or tier_list.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Check if tier list is paid
    if not tier_list.is_paid:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Payment required to fill tier list"
        )
    
    # Delete the item
    await tier_list_repository.delete_item(item_id)
    return None
