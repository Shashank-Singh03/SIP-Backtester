"""
SIP Backtester - FastAPI Application
India-focused SIP and Mutual Fund Backtesting Platform
"""

import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.routers import funds, simulation, rebalance

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("SIP Backtester API starting up...")
    yield
    logger.info("SIP Backtester API shutting down...")


app = FastAPI(
    title="SIP Backtester API",
    description="India-focused SIP and Mutual Fund Backtesting Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


# Include routers
app.include_router(funds.router, prefix="/api", tags=["Funds"])
app.include_router(simulation.router, prefix="/api", tags=["Simulation"])
app.include_router(rebalance.router, prefix="/api", tags=["Rebalance"])


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "SIP Backtester API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "components": {
            "api": "operational",
            "data": "operational"
        }
    }
