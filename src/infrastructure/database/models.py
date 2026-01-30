"""Database models using SQLAlchemy"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    company_logos = relationship("CompanyLogoModel", back_populates="user")
    tier_lists = relationship("TierListModel", back_populates="user")
    pdf_exports = relationship("PDFExportModel", back_populates="user")


class CompanyLogoModel(Base):
    __tablename__ = "company_logos"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_name = Column(String(100), nullable=False, index=True)
    logo_url = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("UserModel", back_populates="company_logos")
    tier_list_items = relationship("TierListItemModel", back_populates="logo")


class TierListModel(Base):
    __tablename__ = "tier_lists"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), default="Ma Tier List")
    is_paid = Column(Boolean, default=False)
    payment_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("UserModel", back_populates="tier_lists")
    items = relationship("TierListItemModel", back_populates="tier_list", cascade="all, delete-orphan")
    pdf_exports = relationship("PDFExportModel", back_populates="tier_list")


class TierListItemModel(Base):
    __tablename__ = "tier_list_items"
    
    id = Column(Integer, primary_key=True, index=True)
    tier_list_id = Column(Integer, ForeignKey("tier_lists.id"), nullable=False)
    logo_id = Column(Integer, ForeignKey("company_logos.id"), nullable=False)
    category = Column(String(1), nullable=False)  # S, A, B, C, D
    position = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    tier_list = relationship("TierListModel", back_populates="items")
    logo = relationship("CompanyLogoModel", back_populates="tier_list_items")


class PDFExportModel(Base):
    __tablename__ = "pdf_exports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tier_list_id = Column(Integer, ForeignKey("tier_lists.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    s3_url = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("UserModel", back_populates="pdf_exports")
    tier_list = relationship("TierListModel", back_populates="pdf_exports")
