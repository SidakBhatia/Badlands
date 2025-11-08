from fastapi import FastAPI

from ignis.api.routes import router


def create_app() -> FastAPI:
    """
    Application factory so we can reuse the same app instance in tests and scripts.
    """
    app = FastAPI(
        title="Ignis Early Warning Network",
        description="Satellite-ground fusion for community wildfire readiness.",
        version="0.1.0",
    )
    app.include_router(router)
    return app


app = create_app()

