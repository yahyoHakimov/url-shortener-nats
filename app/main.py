from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import logging
import os

from app.database import engine
from app.models import Base
from app.core.nats_client import nats_client
from app.modules.shortener import router as shortener_router
from app.modules.shortener import register_shortener_handlers
from app.modules.analytics import register_analytics_handlers

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup & Shutdown"""
    logger.info("Starting URL Shortener with NATS...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    # Connect NATS
    nats_url = os.getenv("NATS_URL", "nats://localhost:4222")
    await nats_client.connect([nats_url])
    
    # Register handlers
    await register_shortener_handlers()
    await register_analytics_handlers()
    
    logger.info("🚀 Application started!")
    
    yield
    
    await nats_client.disconnect()
    logger.info("Application stopped")

app = FastAPI(
    title="URL Shortener with NATS",
    description="URL shortener using modular monolith + NATS",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root (serve frontend)
@app.get("/", include_in_schema=False)
def root():
    return FileResponse("frontend/index.html")

# Include routers (MUST be after root)
app.include_router(shortener_router)