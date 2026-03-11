from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.messages import router as messages_router

from app.init_data import create_initial_transaction


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_initial_transaction()
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(health_router)
app.include_router(messages_router)