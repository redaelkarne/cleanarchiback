"""Tier list use cases"""
from typing import List
from datetime import datetime

from src.domain.entities import TierList, TierListItem
from src.domain.repositories import ITierListRepository, ICompanyLogoRepository
from src.domain.exceptions import EntityNotFoundException, PaymentRequiredException
from src.application.dtos import (
    TierListItemCreateDTO,
    TierListItemUpdateDTO,
    TierListResponseDTO,
    TierListItemResponseDTO,
    CompanyLogoResponseDTO
)


class GetOrCreateTierListUseCase:
    """Use case to get or create user's tier list"""
    
    def __init__(
        self,
        tier_list_repository: ITierListRepository,
        logo_repository: ICompanyLogoRepository
    ):
        self.tier_list_repository = tier_list_repository
        self.logo_repository = logo_repository
    
    async def execute(self, user_id: int) -> TierListResponseDTO:
        """Get or create tier list for user"""
        tier_list = await self.tier_list_repository.get_by_user_id(user_id)
        
        if not tier_list:
            # Create new tier list
            tier_list = TierList(
                user_id=user_id,
                title="Ma Tier List",
                is_paid=False,
                created_at=datetime.utcnow()
            )
            tier_list = await self.tier_list_repository.create(tier_list)
        
        # Get items with logo details
        items = await self.tier_list_repository.get_items(tier_list.id)
        items_dto = []
        
        for item in items:
            logo = await self.logo_repository.get_by_id(item.logo_id)
            logo_dto = CompanyLogoResponseDTO(
                id=logo.id,
                user_id=logo.user_id,
                company_name=logo.company_name,
                logo_url=logo.logo_url,
                created_at=logo.created_at
            ) if logo else None
            
            items_dto.append(TierListItemResponseDTO(
                id=item.id,
                logo_id=item.logo_id,
                category=item.category,
                position=item.position,
                logo=logo_dto
            ))
        
        return TierListResponseDTO(
            id=tier_list.id,
            user_id=tier_list.user_id,
            title=tier_list.title,
            is_paid=tier_list.is_paid,
            created_at=tier_list.created_at,
            items=items_dto
        )


class AddTierListItemUseCase:
    """Use case to add item to tier list"""
    
    def __init__(self, tier_list_repository: ITierListRepository):
        self.tier_list_repository = tier_list_repository
    
    async def execute(
        self,
        tier_list_id: int,
        user_id: int,
        dto: TierListItemCreateDTO
    ) -> TierListItemResponseDTO:
        """Add item to tier list - requires payment"""
        # Get tier list
        tier_list = await self.tier_list_repository.get_by_id(tier_list_id)
        if not tier_list:
            raise EntityNotFoundException("Tier list not found")
        
        # Check if user owns the tier list
        if tier_list.user_id != user_id:
            raise EntityNotFoundException("Tier list not found")
        
        # Check if payment is done (bonus requirement)
        if not tier_list.is_paid:
            raise PaymentRequiredException()
        
        # Create item
        item = TierListItem(
            tier_list_id=tier_list_id,
            logo_id=dto.logo_id,
            category=dto.category,
            position=dto.position,
            created_at=datetime.utcnow()
        )
        
        created_item = await self.tier_list_repository.add_item(item)
        
        return TierListItemResponseDTO(
            id=created_item.id,
            logo_id=created_item.logo_id,
            category=created_item.category,
            position=created_item.position
        )


class UpdateTierListItemUseCase:
    """Use case to update tier list item"""
    
    def __init__(self, tier_list_repository: ITierListRepository):
        self.tier_list_repository = tier_list_repository
    
    async def execute(
        self,
        item_id: int,
        user_id: int,
        dto: TierListItemUpdateDTO
    ) -> TierListItemResponseDTO:
        """Update tier list item position/category"""
        # Get all items to find the one to update
        # This is simplified - in a real app we'd have a get_item_by_id method
        tier_list = await self.tier_list_repository.get_by_user_id(user_id)
        if not tier_list:
            raise EntityNotFoundException("Tier list not found")
        
        items = await self.tier_list_repository.get_items(tier_list.id)
        item = next((i for i in items if i.id == item_id), None)
        
        if not item:
            raise EntityNotFoundException("Item not found")
        
        # Update item
        item.category = dto.category
        item.position = dto.position
        item.updated_at = datetime.utcnow()
        
        updated_item = await self.tier_list_repository.update_item(item)
        
        return TierListItemResponseDTO(
            id=updated_item.id,
            logo_id=updated_item.logo_id,
            category=updated_item.category,
            position=updated_item.position
        )
