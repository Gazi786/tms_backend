from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import router as api_router
from app.core.exceptions import http_exception_handler


def create_app():
    app = FastAPI(
        title="TMS Backend",
        version="1.0.0"
    )

    # CORS (Frontend se API call allow karega)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # include ALL routers
    app.include_router(api_router, prefix="/api")

    # global exception handler
    app.add_exception_handler(Exception, http_exception_handler)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
