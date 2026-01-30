"""Domain repository interfaces"""
from abc import ABC, abstractmethod
from typing import Optional, List
from src.domain.entities import User, CompanyLogo, TierList, TierListItem, PDFExport


class IUserRepository(ABC):
    """User repository interface"""
    
    @abstractmethod
    async def create(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        pass


class ICompanyLogoRepository(ABC):
    """Company logo repository interface"""
    
    @abstractmethod
    async def create(self, logo: CompanyLogo) -> CompanyLogo:
        pass
    
    @abstractmethod
    async def get_by_id(self, logo_id: int) -> Optional[CompanyLogo]:
        pass
    
    @abstractmethod
    async def get_by_company_name(self, company_name: str, user_id: int) -> Optional[CompanyLogo]:
        pass
    
    @abstractmethod
    async def get_all(self, user_id: int) -> List[CompanyLogo]:
        pass
    
    @abstractmethod
    async def count(self, user_id: int) -> int:
        pass


class ITierListRepository(ABC):
    """Tier list repository interface"""
    
    @abstractmethod
    async def create(self, tier_list: TierList) -> TierList:
        pass
    
    @abstractmethod
    async def get_by_id(self, tier_list_id: int) -> Optional[TierList]:
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: int) -> Optional[TierList]:
        pass
    
    @abstractmethod
    async def update(self, tier_list: TierList) -> TierList:
        pass
    
    @abstractmethod
    async def add_item(self, item: TierListItem) -> TierListItem:
        pass
    
    @abstractmethod
    async def update_item(self, item: TierListItem) -> TierListItem:
        pass
    
    @abstractmethod
    async def get_items(self, tier_list_id: int) -> List[TierListItem]:
        pass


class IPDFExportRepository(ABC):
    """PDF export repository interface"""
    
    @abstractmethod
    async def create(self, pdf_export: PDFExport) -> PDFExport:
        pass
    
    @abstractmethod
    async def get_by_id(self, export_id: int) -> Optional[PDFExport]:
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: int) -> List[PDFExport]:
        pass
