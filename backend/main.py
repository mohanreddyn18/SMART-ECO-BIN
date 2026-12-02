import os
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ecosort.main")
logger.info("Starting public EcoSort API; authentication routes are disabled")

# Import route routers
from app.routes.predict import router as predict_router
from app.routes.history import router as history_router
from app.routes.analytics import router as analytics_router
from app.routes.sanitation import router as sanitation_router
from app.routes.anomalies import router as anomalies_router
from app.routes.predictions import router as predictions_router
from app.routes.ai import router as ai_router
from app.routes.detection import router as detection_router

app = FastAPI(
    title="RJ 147 — EcoSort AI Backend Gateway",
    description="FastAPI service for MobileNetV2 waste segregation, data-driven sanitation intelligence, and Gemini AI assistants.",
    version="1.0.0"
)

# Enable CORS for frontend Vite dev server & production Cloud Run origins
default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

cors_origins_env = os.getenv("CORS_ORIGINS", "").strip()
if cors_origins_env:
    custom_origins = [orig.strip() for orig in cors_origins_env.split(",") if orig.strip()]
    allowed_origins = list(dict.fromkeys(default_origins + custom_origins))
else:
    allowed_origins = default_origins

logger.info(f"Configured CORS allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root Welcome endpoint
@app.get("/", tags=["Root"])
async def root():
    from app.services.model_service import classifier_service
    return {
        "project": "RJ 147 — Smart Waste Segregation and Sanitation System",
        "app_name": "EcoSort AI API Gateway",
        "status": "online",
        "model_loaded": classifier_service.is_loaded,
        "model_architecture": "MobileNetV2 (12 Classes) PyTorch",
        "documentation_url": "http://127.0.0.1:8000/docs",
        "health_check_url": "http://127.0.0.1:8000/health",
        "frontend_url": "http://127.0.0.1:5173",
        "endpoints": {
            "predict": "/api/predict (POST)",
            "history": "/api/history (GET)",
            "analytics": "/api/analytics (GET)",
            "sanitation": "/api/sanitation (GET)",
            "anomalies": "/api/anomalies (GET)",
            "predictive_insights": "/api/predictive-insights (GET)",
            "wasteai": "/api/wasteai (POST)",
            "sanitationai": "/api/sanitationai (POST)"
        }
    }

from app.models.schemas import StorageStatusResponse

# Health endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    from app.services.model_service import classifier_service
    from app.services.storage_service import storage_service
    return {
        "status": "healthy" if classifier_service.is_loaded else "degraded",
        "service": "EcoSort AI API Gateway",
        "version": "1.0.0",
        "model_loaded": classifier_service.is_loaded,
        "mode": "Software-Only (Pure Computational Intelligence)",
        "hardware_sensors": False,
        "storage_mode": storage_service.get_status()["mode"]
    }

# Safe Storage Status endpoint
@app.get("/api/storage/status", tags=["Storage"], response_model=StorageStatusResponse)
async def get_storage_status():
    from app.services.storage_service import storage_service
    return storage_service.get_status()

# Transparent Public Service Security Posture endpoint
@app.get("/api/security/posture", tags=["Security"])
async def get_security_posture():
    """Reports the public-only security and data-retention posture."""
    return {
        "authentication_required": False,
        "admin_auth_configured": False,
        "server_side_token_verification": False,
        "rbac_enforced": False,
        "admin_routes_public": False,
        "cors_origins_count": len(allowed_origins),
        "cors_custom_configured": bool(cors_origins_env),
        "citizen_privacy_zero_retention": not os.getenv("GCS_IMAGE_STORAGE_ENABLED", "false").lower() == "true",
        "public_read_routes": ["/api/history", "/api/analytics", "/api/sanitation", "/api/anomalies", "/api/predictive-insights"],
        "citizen_isolated_history": False,
        "rate_limiting_active": True,
        "notes": (
            "Public anonymous operation. Sensitive personal accounts are not collected or retained."
        )
    }

# Register API routes with /api prefix
app.include_router(predict_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(sanitation_router, prefix="/api")
app.include_router(anomalies_router, prefix="/api")
app.include_router(predictions_router, prefix="/api")
app.include_router(ai_router, prefix="/api")
app.include_router(detection_router, prefix="/api")

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred.", "error": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
