"""SQLAlchemy repository implementations"""
from typing import Optional, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.entities import User, CompanyLogo, TierList, TierListItem, PDFExport
from src.domain.repositories import (
    IUserRepository,
    ICompanyLogoRepository,
    ITierListRepository,
    IPDFExportRepository
)
from src.infrastructure.database.models import (
    UserModel,
    CompanyLogoModel,
    TierListModel,
    TierListItemModel,
    PDFExportModel
)


class UserRepository(IUserRepository):
    """User repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, user: User) -> User:
        db_user = UserModel(
            email=user.email,
            username=user.username,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
            created_at=user.created_at
        )
        self.session.add(db_user)
        await self.session.commit()
        await self.session.refresh(db_user)
        return self._to_entity(db_user)
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None
    
    async def get_by_username(self, username: str) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None
    
    def _to_entity(self, model: UserModel) -> User:
        return User(
            id=model.id,
            email=model.email,
            username=model.username,
            hashed_password=model.hashed_password,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )


class CompanyLogoRepository(ICompanyLogoRepository):
    """Company logo repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, logo: CompanyLogo) -> CompanyLogo:
        db_logo = CompanyLogoModel(
            user_id=logo.user_id,
            company_name=logo.company_name,
            logo_url=logo.logo_url
        )
        self.session.add(db_logo)
        await self.session.commit()
        await self.session.refresh(db_logo)
        return self._to_entity(db_logo)
    
    async def get_by_id(self, logo_id: int) -> Optional[CompanyLogo]:
        result = await self.session.execute(
            select(CompanyLogoModel).where(CompanyLogoModel.id == logo_id)
        )
        db_logo = result.scalar_one_or_none()
        return self._to_entity(db_logo) if db_logo else None
    
    async def get_by_company_name(self, company_name: str, user_id: int) -> Optional[CompanyLogo]:
        result = await self.session.execute(
            select(CompanyLogoModel).where(
                CompanyLogoModel.company_name == company_name,
                CompanyLogoModel.user_id == user_id
            )
        )
        db_logo = result.scalar_one_or_none()
        return self._to_entity(db_logo) if db_logo else None
    
    async def get_all(self, user_id: int) -> List[CompanyLogo]:
        result = await self.session.execute(
            select(CompanyLogoModel).where(CompanyLogoModel.user_id == user_id)
        )
        db_logos = result.scalars().all()
        return [self._to_entity(logo) for logo in db_logos]
    
    async def count(self, user_id: int) -> int:
        result = await self.session.execute(
            select(func.count(CompanyLogoModel.id)).where(CompanyLogoModel.user_id == user_id)
        )
        return result.scalar()
    
    async def delete(self, logo_id: int) -> None:
        result = await self.session.execute(
            select(CompanyLogoModel).where(CompanyLogoModel.id == logo_id)
        )
        db_logo = result.scalar_one_or_none()
        if db_logo:
            await self.session.delete(db_logo)
            await self.session.commit()
    
    def _to_entity(self, model: CompanyLogoModel) -> CompanyLogo:
        return CompanyLogo(
            id=model.id,
            user_id=model.user_id,
            company_name=model.company_name,
            logo_url=model.logo_url,
            created_at=model.created_at
        )


class TierListRepository(ITierListRepository):
    """Tier list repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, tier_list: TierList) -> TierList:
        db_tier_list = TierListModel(
            user_id=tier_list.user_id,
            title=tier_list.title,
            is_paid=tier_list.is_paid,
            created_at=tier_list.created_at
        )
        self.session.add(db_tier_list)
        await self.session.commit()
        await self.session.refresh(db_tier_list)
        return self._to_entity(db_tier_list)
    
    async def get_by_id(self, tier_list_id: int) -> Optional[TierList]:
        result = await self.session.execute(
            select(TierListModel)
            .options(selectinload(TierListModel.items))
            .where(TierListModel.id == tier_list_id)
        )
        db_tier_list = result.scalar_one_or_none()
        return self._to_entity(db_tier_list) if db_tier_list else None
    
    async def get_by_user_id(self, user_id: int) -> Optional[TierList]:
        result = await self.session.execute(
            select(TierListModel)
            .options(selectinload(TierListModel.items))
            .where(TierListModel.user_id == user_id)
        )
        db_tier_list = result.scalar_one_or_none()
        return self._to_entity(db_tier_list) if db_tier_list else None
    
    async def update(self, tier_list: TierList) -> TierList:
        result = await self.session.execute(
            select(TierListModel).where(TierListModel.id == tier_list.id)
        )
        db_tier_list = result.scalar_one_or_none()
        if db_tier_list:
            db_tier_list.title = tier_list.title
            db_tier_list.is_paid = tier_list.is_paid
            db_tier_list.payment_id = tier_list.payment_id
            await self.session.commit()
            await self.session.refresh(db_tier_list)
        return self._to_entity(db_tier_list)
    
    async def add_item(self, item: TierListItem) -> TierListItem:
        db_item = TierListItemModel(
            tier_list_id=item.tier_list_id,
            logo_id=item.logo_id,
            category=item.category,
            position=item.position,
            created_at=item.created_at
        )
        self.session.add(db_item)
        await self.session.commit()
        await self.session.refresh(db_item)
        return self._to_item_entity(db_item)
    
    async def update_item(self, item: TierListItem) -> TierListItem:
        result = await self.session.execute(
            select(TierListItemModel).where(TierListItemModel.id == item.id)
        )
        db_item = result.scalar_one_or_none()
        if db_item:
            db_item.category = item.category
            db_item.position = item.position
            db_item.updated_at = item.updated_at
            await self.session.commit()
            await self.session.refresh(db_item)
        return self._to_item_entity(db_item)
    
    async def get_items(self, tier_list_id: int) -> List[TierListItem]:
        result = await self.session.execute(
            select(TierListItemModel)
            .where(TierListItemModel.tier_list_id == tier_list_id)
            .order_by(TierListItemModel.category, TierListItemModel.position)
        )
        db_items = result.scalars().all()
        return [self._to_item_entity(item) for item in db_items]
    
    async def get_item_by_id(self, item_id: int) -> Optional[TierListItem]:
        result = await self.session.execute(
            select(TierListItemModel).where(TierListItemModel.id == item_id)
        )
        db_item = result.scalar_one_or_none()
        return self._to_item_entity(db_item) if db_item else None
    
    async def delete_item(self, item_id: int) -> None:
        result = await self.session.execute(
            select(TierListItemModel).where(TierListItemModel.id == item_id)
        )
        db_item = result.scalar_one_or_none()
        if db_item:
            await self.session.delete(db_item)
            await self.session.commit()
    
    def _to_entity(self, model: TierListModel) -> TierList:
        return TierList(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            is_paid=model.is_paid,
            payment_id=model.payment_id,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _to_item_entity(self, model: TierListItemModel) -> TierListItem:
        return TierListItem(
            id=model.id,
            tier_list_id=model.tier_list_id,
            logo_id=model.logo_id,
            category=model.category,
            position=model.position,
            created_at=model.created_at,
            updated_at=model.updated_at
        )


class PDFExportRepository(IPDFExportRepository):
    """PDF export repository implementation"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, pdf_export: PDFExport) -> PDFExport:
        db_export = PDFExportModel(
            user_id=pdf_export.user_id,
            tier_list_id=pdf_export.tier_list_id,
            file_name=pdf_export.file_name,
            s3_url=pdf_export.s3_url,
            created_at=pdf_export.created_at
        )
        self.session.add(db_export)
        await self.session.commit()
        await self.session.refresh(db_export)
        return self._to_entity(db_export)
    
    async def get_by_id(self, export_id: int) -> Optional[PDFExport]:
        result = await self.session.execute(
            select(PDFExportModel).where(PDFExportModel.id == export_id)
        )
        db_export = result.scalar_one_or_none()
        return self._to_entity(db_export) if db_export else None
    
    async def get_by_user_id(self, user_id: int) -> List[PDFExport]:
        result = await self.session.execute(
            select(PDFExportModel)
            .where(PDFExportModel.user_id == user_id)
            .order_by(PDFExportModel.created_at.desc())
        )
        db_exports = result.scalars().all()
        return [self._to_entity(export) for export in db_exports]
    
    def _to_entity(self, model: PDFExportModel) -> PDFExport:
        return PDFExport(
            id=model.id,
            user_id=model.user_id,
            tier_list_id=model.tier_list_id,
            file_name=model.file_name,
            s3_url=model.s3_url,
            created_at=model.created_at
        )
