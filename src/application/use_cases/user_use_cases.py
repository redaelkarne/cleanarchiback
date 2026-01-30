"""User use cases"""
from typing import Optional
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import JWTError, jwt

from src.domain.entities import User
from src.domain.repositories import IUserRepository
from src.domain.exceptions import DuplicateEntityException, UnauthorizedException
from src.application.dtos import UserRegisterDTO, UserLoginDTO, UserResponseDTO, TokenDTO


# Configure bcrypt with specific rounds to avoid issues
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


class RegisterUserUseCase:
    """Use case for user registration"""
    
    def __init__(
        self,
        user_repository: IUserRepository,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30
    ):
        self.user_repository = user_repository
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
    
    async def execute(self, dto: UserRegisterDTO) -> TokenDTO:
        """Register a new user"""
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(dto.email)
        if existing_user:
            raise DuplicateEntityException("User with this email already exists")
        
        existing_username = await self.user_repository.get_by_username(dto.username)
        if existing_username:
            raise DuplicateEntityException("Username already taken")
        
        # Create user
        hashed_password = pwd_context.hash(dto.password)
        user = User(
            email=dto.email,
            username=dto.username,
            hashed_password=hashed_password,
            created_at=datetime.utcnow()
        )
        
        created_user = await self.user_repository.create(user)
        
        # Generate token
        access_token = self._create_access_token({"sub": created_user.email})
        return TokenDTO(access_token=access_token)
    
    def _create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt


class LoginUserUseCase:
    """Use case for user login"""
    
    def __init__(
        self,
        user_repository: IUserRepository,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30
    ):
        self.user_repository = user_repository
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
    
    async def execute(self, dto: UserLoginDTO) -> TokenDTO:
        """Login user - accepts either email or username"""
        # Try to find user by email first (if identifier contains @)
        if '@' in dto.identifier:
            user = await self.user_repository.get_by_email(dto.identifier)
        else:
            # Otherwise treat as username
            user = await self.user_repository.get_by_username(dto.identifier)
        
        if not user or not pwd_context.verify(dto.password, user.hashed_password):
            raise UnauthorizedException("Invalid credentials")
        
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        
        access_token = self._create_access_token({"sub": user.email})
        return TokenDTO(access_token=access_token)
    
    def _create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt


class GetCurrentUserUseCase:
    """Use case to get current authenticated user"""
    
    def __init__(
        self,
        user_repository: IUserRepository,
        secret_key: str,
        algorithm: str = "HS256"
    ):
        self.user_repository = user_repository
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    async def execute(self, token: str) -> User:
        """Get current user from token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            email: str = payload.get("sub")
            if email is None:
                raise UnauthorizedException("Invalid token")
        except JWTError:
            raise UnauthorizedException("Invalid token")
        
        user = await self.user_repository.get_by_email(email)
        if user is None:
            raise UnauthorizedException("User not found")
        
        return user
