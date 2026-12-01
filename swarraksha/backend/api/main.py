from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.call_routes import router as call_router


app = FastAPI(
    title="SwarRaksha API",
    version="1.0.0",
    description="Real-time AI voice deepfake and fraud detection backend",
)


# =========================================================
# CORS
# Allows the React frontend running on localhost:5173
# to communicate with the FastAPI backend on port 8000.
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# ROUTES
# =========================================================

app.include_router(call_router)


# =========================================================
# BASIC ENDPOINTS
# =========================================================

@app.get("/")
def root():
    return {
        "name": "SwarRaksha API",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SwarRaksha API",
    }