
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.chat import router as chat_router

# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(name)s - "
        "%(levelname)s - %(message)s"
    )
)

logger = logging.getLogger(__name__)

# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="StudentOnboard AI Integration",
    description=(
        "AI-powered StudentOnboard chatbot "
        "with Retrieval-Augmented Generation (RAG), "
        "Ollama and Qdrant."
    ),
    version="1.0.0"
)

# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# --------------------------------------------------
# REGISTER CHAT ROUTER
# --------------------------------------------------

# The chat router already defines prefix="/api".
# Do not add another prefix here.

app.include_router(chat_router)

# --------------------------------------------------
# HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
async def home():
    return {
        "application": "StudentOnboard AI Integration",
        "version": "1.0.0",
        "status": "running",
        "message": (
            "Welcome to StudentOnboard AI Integration"
        )
    }

# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "application": "StudentOnboard",
        "version": "1.0.0"
    }

# --------------------------------------------------
# STARTUP EVENT
# --------------------------------------------------

@app.on_event("startup")
async def startup_event():
    logger.info(
        "StudentOnboard AI Integration started."
    )
    logger.info("Chat endpoint: /api/chat")
    logger.info("Health endpoint: /api/health")
    logger.info("Swagger documentation: /docs")

# --------------------------------------------------
# SHUTDOWN EVENT
# --------------------------------------------------

@app.on_event("shutdown")
async def shutdown_event():
    logger.info(
        "StudentOnboard AI Integration shutting down."
    )
