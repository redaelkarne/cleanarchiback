"""Database configuration"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from src.infrastructure.database.models import Base


class Database:
    """Database connection manager"""
    
    def __init__(self, database_url: str):
        # Convert mysql+pymysql to mysql+aiomysql for async support
        self.async_database_url = database_url.replace(
            "mysql+pymysql://",
            "mysql+aiomysql://"
        )
        
        # Create async engine
        self.engine = create_async_engine(
            self.async_database_url,
            echo=False,
            pool_pre_ping=True
        )
        
        self.async_session_factory = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    async def create_tables(self):
        """Create all tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def get_session(self) -> AsyncSession:
        """Get async database session"""
        async with self.async_session_factory() as session:
            yield session
    
    async def close(self):
        """Close database connection"""
        await self.engine.dispose()
