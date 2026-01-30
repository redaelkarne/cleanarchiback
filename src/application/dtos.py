"""Application DTOs (Data Transfer Objects)"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# User DTOs
class UserRegisterDTO(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)


class UserLoginDTO(BaseModel):
    identifier: str  # Can be email or username
    password: str


class UserResponseDTO(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Company Logo DTOs
class CompanyLogoCreateDTO(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=100)


class CompanyLogoResponseDTO(BaseModel):
    id: int
    user_id: int
    company_name: str
    logo_url: str
    created_at: datetime

    class Config:
        from_attributes = True


# Tier List DTOs
class TierListItemCreateDTO(BaseModel):
    logo_id: int
    category: str = Field(..., pattern="^[SABCD]$")
    position: int = Field(..., ge=0)


class TierListItemUpdateDTO(BaseModel):
    category: str = Field(..., pattern="^[SABCD]$")
    position: int = Field(..., ge=0)


class TierListItemResponseDTO(BaseModel):
    id: int
    logo_id: int
    category: str
    position: int
    logo: Optional[CompanyLogoResponseDTO] = None

    class Config:
        from_attributes = True


class TierListResponseDTO(BaseModel):
    id: int
    user_id: int
    title: str
    is_paid: bool
    created_at: datetime
    items: List[TierListItemResponseDTO] = []

    class Config:
        from_attributes = True


# PDF Export DTOs
class PDFExportRequestDTO(BaseModel):
    tier_list_id: int


class PDFExportResponseDTO(BaseModel):
    id: int
    file_name: str
    s3_url: str
    created_at: datetime

    class Config:
        from_attributes = True


# Payment DTOs
class PaymentIntentDTO(BaseModel):
    amount: int
    currency: str = "eur"


class PaymentConfirmDTO(BaseModel):
    payment_intent_id: str
