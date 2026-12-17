from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from backend.app.api.router import api_router
from backend.app.core.logger import logger
from backend.app.database.engine import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Service Desk API")
    yield
    logger.info("Shutting down Service Desk API")
    await engine.dispose()


app = FastAPI(
    title="Service Desk API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(api_router)

if __name__ == "__main__":
    uvicorn.run(
        "backend.app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
