"""FastAPI authentication dependencies"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities import User
from src.domain.exceptions import UnauthorizedException
from src.infrastructure.database.database import Database
from src.infrastructure.database.repositories import UserRepository
from src.application.use_cases.user_use_cases import GetCurrentUserUseCase
from src.presentation.config import get_settings


security = HTTPBearer()


async def get_db_session():
    """Dependency to get database session"""
    settings = get_settings()
    db = Database(settings.database_url)
    async for session in db.get_session():
        yield session


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_db_session)
) -> User:
    """Dependency to get current authenticated user"""
    settings = get_settings()
    token = credentials.credentials
    
    user_repository = UserRepository(session)
    use_case = GetCurrentUserUseCase(
        user_repository=user_repository,
        secret_key=settings.secret_key,
        algorithm=settings.algorithm
    )
    
    try:
        user = await use_case.execute(token)
        return user
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
