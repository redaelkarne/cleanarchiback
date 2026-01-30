"""PDF export use cases"""
from datetime import datetime

from src.domain.entities import PDFExport, TierList
from src.domain.repositories import ITierListRepository, IPDFExportRepository, ICompanyLogoRepository
from src.domain.exceptions import EntityNotFoundException, PaymentRequiredException
from src.application.dtos import PDFExportRequestDTO, PDFExportResponseDTO


class ExportTierListToPDFUseCase:
    """Use case to export tier list to PDF"""
    
    def __init__(
        self,
        tier_list_repository: ITierListRepository,
        pdf_export_repository: IPDFExportRepository,
        logo_repository: ICompanyLogoRepository,
        pdf_generator_service,  # External service
        s3_storage_service,  # External service
    ):
        self.tier_list_repository = tier_list_repository
        self.pdf_export_repository = pdf_export_repository
        self.logo_repository = logo_repository
        self.pdf_generator_service = pdf_generator_service
        self.s3_storage_service = s3_storage_service
    
    async def execute(
        self,
        user_id: int,
        dto: PDFExportRequestDTO
    ) -> PDFExportResponseDTO:
        """Export tier list to PDF and store in S3"""
        # Get tier list
        tier_list = await self.tier_list_repository.get_by_id(dto.tier_list_id)
        if not tier_list or tier_list.user_id != user_id:
            raise EntityNotFoundException("Tier list not found")
        
        # Check if payment is done
        if not tier_list.is_paid:
            raise PaymentRequiredException()
        
        # Get items with logos
        items = await self.tier_list_repository.get_items(tier_list.id)
        
        # Organize by category
        tier_data = {'S': [], 'A': [], 'B': [], 'C': [], 'D': []}
        for item in items:
            logo = await self.logo_repository.get_by_id(item.logo_id)
            if logo:
                tier_data[item.category].append({
                    'company_name': logo.company_name,
                    'logo_url': logo.logo_url,
                    'position': item.position
                })
        
        # Generate PDF
        pdf_bytes = await self.pdf_generator_service.generate_tier_list_pdf(
            tier_list.title,
            tier_data
        )
        
        # Upload to S3
        file_name = f"tierlist_{user_id}_{tier_list.id}_{datetime.utcnow().timestamp()}.pdf"
        s3_url = await self.s3_storage_service.upload_pdf(file_name, pdf_bytes)
        
        # Save export record
        pdf_export = PDFExport(
            user_id=user_id,
            tier_list_id=tier_list.id,
            file_name=file_name,
            s3_url=s3_url,
            created_at=datetime.utcnow()
        )
        
        created_export = await self.pdf_export_repository.create(pdf_export)
        
        return PDFExportResponseDTO(
            id=created_export.id,
            file_name=created_export.file_name,
            s3_url=created_export.s3_url,
            created_at=created_export.created_at
        )
