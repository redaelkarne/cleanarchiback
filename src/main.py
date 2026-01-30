"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.presentation.config import get_settings
from src.presentation.api import auth, logos, tierlists, payments, exports
from src.infrastructure.database.database import Database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for the application"""
    settings = get_settings()
    
    # Startup: Create database tables
    db = Database(settings.database_url)
    await db.create_tables()
    print("Database tables created")
    
    yield
    
    # Shutdown: Close database connection
    await db.close()
    print("Database connection closed")


# Create FastAPI app
app = FastAPI(
    title="Téel Tier List API",
    description="API REST pour la gestion de tier lists d'entreprises",
    version="1.0.0",
    docs_url="/swagger-ui/index.html",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(logos.router)
app.include_router(tierlists.router)
app.include_router(payments.router)
app.include_router(exports.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Bienvenue sur l'API Téel Tier List",
        "version": "1.0.0",
        "docs": "/swagger-ui/index.html"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )
