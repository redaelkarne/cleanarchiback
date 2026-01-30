"""Domain entities - Core business objects"""
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class User:
    """User entity"""
    id: Optional[int] = None
    email: str = ""
    username: str = ""
    hashed_password: str = ""
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        if not self.email or not self.username:
            raise ValueError("Email and username are required")


@dataclass
class CompanyLogo:
    """Company logo entity"""
    id: Optional[int] = None
    user_id: Optional[int] = None
    company_name: str = ""
    logo_url: str = ""
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.company_name:
            raise ValueError("Company name is required")


@dataclass
class TierListItem:
    """Individual item in a tier list"""
    id: Optional[int] = None
    tier_list_id: Optional[int] = None
    logo_id: int = 0
    category: str = ""  # S, A, B, C, D
    position: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        valid_categories = ['S', 'A', 'B', 'C', 'D']
        if self.category not in valid_categories:
            raise ValueError(f"Category must be one of {valid_categories}")


@dataclass
class TierList:
    """User's tier list"""
    id: Optional[int] = None
    user_id: int = 0
    title: str = "Ma Tier List"
    is_paid: bool = False
    payment_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    items: list[TierListItem] = field(default_factory=list)


@dataclass
class PDFExport:
    """PDF export record"""
    id: Optional[int] = None
    user_id: int = 0
    tier_list_id: int = 0
    file_name: str = ""
    s3_url: str = ""
    created_at: Optional[datetime] = None
