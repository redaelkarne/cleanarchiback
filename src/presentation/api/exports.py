"""PDF export endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos import PDFExportRequestDTO, PDFExportResponseDTO
from src.application.use_cases.pdf_use_cases import ExportTierListToPDFUseCase
from src.infrastructure.database.repositories import (
    TierListRepository,
    PDFExportRepository,
    CompanyLogoRepository
)
from src.infrastructure.external.pdf_service import PDFGeneratorService
from src.infrastructure.external.s3_service import MinIOService
from src.presentation.dependencies import get_db_session, get_current_user
from src.presentation.config import get_settings
from src.domain.exceptions import EntityNotFoundException, PaymentRequiredException
from src.domain.entities import User


router = APIRouter(prefix="/exports", tags=["PDF Exports"])


@router.post("/pdf", response_model=PDFExportResponseDTO, status_code=status.HTTP_201_CREATED)
async def export_tierlist_to_pdf(
    export_data: PDFExportRequestDTO,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """
    Export tier list to PDF and store in S3
    
    Note: Requires payment to be completed first
    """
    settings = get_settings()
    
    tier_list_repository = TierListRepository(session)
    pdf_export_repository = PDFExportRepository(session)
    logo_repository = CompanyLogoRepository(session)
    
    pdf_generator = PDFGeneratorService()
    s3_service = MinIOService(
        endpoint=settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        bucket_name=settings.minio_bucket_name,
        secure=settings.minio_secure
    )
    
    use_case = ExportTierListToPDFUseCase(
        tier_list_repository=tier_list_repository,
        pdf_export_repository=pdf_export_repository,
        logo_repository=logo_repository,
        pdf_generator_service=pdf_generator,
        s3_storage_service=s3_service
    )
    
    try:
        pdf_export = await use_case.execute(current_user.id, export_data)
        return pdf_export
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
