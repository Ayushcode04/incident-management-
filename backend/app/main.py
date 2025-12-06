from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.db import connect_to_mongo, close_mongo_connection
from app.rag import kb_loader
from app.api import incidents_router, health_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    await connect_to_mongo()
    kb_loader.load_and_index_kb()
    logger.info("Application started")
    yield
    logger.info("Shutting down application...")
    await close_mongo_connection()
    logger.info("Application shut down")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, tags=["health"])
app.include_router(incidents_router, prefix=settings.API_V1_PREFIX, tags=["incidents"])


@app.get("/")
async def root():
    return {
        "message": "Incident Management System API",
        "version": "1.0.0",
        "docs": "/docs"
    }
