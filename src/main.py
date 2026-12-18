from contextlib import asynccontextmanager

from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from src.di import AppProvider
from src.presentation.api.errors import register_error_handlers
from src.presentation.api.routers import apartments, assignments, buildings, employees

def create_app() -> FastAPI:
    container = make_async_container(AppProvider())

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        yield
        await container.close()

    app = FastAPI(title="СААЖ: заселение сотрудников", lifespan=lifespan)
    register_error_handlers(app)

    for module in (buildings, apartments, assignments, employees):
        app.include_router(module.router, prefix="/api/v1")

    setup_dishka(container, app)
    return app

app = create_app()
