"""MinIO S3 storage service"""
from minio import Minio
from minio.error import S3Error
from io import BytesIO


class MinIOService:
    """Service for MinIO S3 storage"""
    
    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        secure: bool = False
    ):
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self.bucket_name = bucket_name
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Create bucket if it doesn't exist"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            print(f"Error creating bucket: {e}")
    
    async def upload_pdf(self, file_name: str, pdf_bytes: bytes) -> str:
        """
        Upload PDF to MinIO
        
        Args:
            file_name: Name of the file
            pdf_bytes: PDF content as bytes
        
        Returns:
            URL of the uploaded file
        """
        try:
            # Upload file
            self.client.put_object(
                self.bucket_name,
                file_name,
                BytesIO(pdf_bytes),
                length=len(pdf_bytes),
                content_type="application/pdf"
            )
            
            # Generate URL (valid for 7 days)
            url = self.client.presigned_get_object(
                self.bucket_name,
                file_name,
                expires=timedelta(days=7)
            )
            
            return url
        except S3Error as e:
            raise Exception(f"Error uploading to S3: {e}")
    
    async def get_pdf_url(self, file_name: str) -> str:
        """Get presigned URL for a PDF file"""
        try:
            url = self.client.presigned_get_object(
                self.bucket_name,
                file_name,
                expires=timedelta(days=7)
            )
            return url
        except S3Error as e:
            raise Exception(f"Error getting URL: {e}")


from datetime import timedelta
