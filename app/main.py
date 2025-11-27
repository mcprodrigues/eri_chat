from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chat
from app.settings import settings
from app.providers.llm_client import OllamaClient
import asyncio
import logging

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(settings.LOG_FILE) if settings.LOG_FILE else logging.NullHandler()
    ]
)

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)

ollama_client = OllamaClient()


@app.get("/", tags=["root"])
async def root():
    return {
        "message": "Eri - Blood Donation Awareness Chat API",
        "version": settings.API_VERSION,
        "status": "running"
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Eri Chat API")
    logger.info(f"Ollama base URL: {settings.OLLAMA_BASE_URL}")
    logger.info(f"Ollama model: {settings.OLLAMA_MODEL}")

    logger.info("Warming up LLM model...")

    for attempt in range(5):
        try:
            logger.info(f"Warm-up attempt {attempt+1}/5")
            await ollama_client.generate(
                prompt="ping",
                temperature=0.0,
                max_tokens=1
            )
            logger.info("Warm-up completed successfully.")
            break
        except Exception as e:
            logger.error(f"Warm-up failed: {e}")
            await asyncio.sleep(3)
    else:
        logger.error("Warm-up failed after 5 attempts.")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Eri Chat API")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
