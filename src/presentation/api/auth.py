"""User authentication endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos import UserRegisterDTO, UserLoginDTO, TokenDTO, UserResponseDTO
from src.application.use_cases.user_use_cases import RegisterUserUseCase, LoginUserUseCase
from src.infrastructure.database.repositories import UserRepository
from src.presentation.dependencies import get_db_session, get_current_user
from src.presentation.config import get_settings
from src.domain.exceptions import DuplicateEntityException, UnauthorizedException
from src.domain.entities import User


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenDTO, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegisterDTO,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Register a new user
    
    Returns:
    - JWT access token
    """
    settings = get_settings()
    user_repository = UserRepository(session)
    
    use_case = RegisterUserUseCase(
        user_repository=user_repository,
        secret_key=settings.secret_key,
        algorithm=settings.algorithm,
        access_token_expire_minutes=settings.access_token_expire_minutes
    )
    
    try:
        token = await use_case.execute(user_data)
        return token
    except DuplicateEntityException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.post("/login", response_model=TokenDTO)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_db_session)
):
    """
    Login user with OAuth2 form data
    
    Args:
        form_data: OAuth2 form with username and password fields
    
    Returns:
    - JWT access token
    """
    settings = get_settings()
    user_repository = UserRepository(session)
    
    # Convert OAuth2 form to DTO
    credentials = UserLoginDTO(
        identifier=form_data.username,  # OAuth2 uses 'username' field (can be email or username)
        password=form_data.password
    )
    
    use_case = LoginUserUseCase(
        user_repository=user_repository,
        secret_key=settings.secret_key,
        algorithm=settings.algorithm,
        access_token_expire_minutes=settings.access_token_expire_minutes
    )
    
    try:
        token = await use_case.execute(credentials)
        return token
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.get("/me", response_model=UserResponseDTO)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user
    """
    return UserResponseDTO(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout user (client should discard the token)
    """
    return {"message": "Successfully logged out"}
