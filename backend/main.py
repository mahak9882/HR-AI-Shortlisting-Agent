"""
HR Resume & LinkedIn Shortlisting Agent - FastAPI Backend
Main application entry point with middleware, CORS, and route registration.
"""
 
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
 
from db import init_db
from candidates import router as candidates
from upload import router as upload
from reports import router as reports
from overrides import router as overrides
from auth import router as auth
from middleware import SecurityMiddleware
from logger import setup_logging
from fastapi.middleware.cors import CORSMiddleware 
# ── Logging Setup ──────────────────────────────────────────────────────────────
setup_logging()
logger = logging.getLogger(__name__)
 
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    logger.info("Starting HR Resume Shortlisting Agent...")
    await init_db()
    logger.info("Database initialized.")
    yield
    logger.info("Shutting down HR Resume Shortlisting Agent.")
 
 
# ── App Factory ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="HR Resume & LinkedIn Shortlisting Agent",
    description="AI-powered candidate screening and ranking platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

 
# ── Middleware ─────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
#app.add_middleware(SecurityMiddleware)
 
 
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Log request timing for performance monitoring."""
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    response.headers["X-Process-Time"] = str(round(duration, 4))
    logger.info(f"{request.method} {request.url.path} — {response.status_code} ({duration:.3f}s)")
    return response
 
 
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
 
 
# ── Routes ─────────────────────────────────────────────────────────────────────
app.include_router(auth,        prefix="/api/auth",       tags=["Authentication"])
app.include_router(upload,      prefix="/api/upload",     tags=["File Upload"])
app.include_router(candidates,  prefix="/api/candidates", tags=["Candidates"])
app.include_router(reports,     prefix="/api/reports",    tags=["Reports"])
app.include_router(overrides,   prefix="/api/overrides",  tags=["Overrides"])
 
 
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "HR Resume Shortlisting Agent API",
        "health": "/api/health",
        "docs": "/api/docs",
        "redoc": "/api/redoc",
    }


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/")
async def root():
    return {"detail": "HR Resume Shortlisting Agent API"}