import logging
from fastapi import FastAPI

from classification_app.api import predict, health, data, monitor
from classification_app.api.utils.loggers import setup_logging
from classification_app.middleware.default_middleware import request_monitor
from classification_app.api.utils.ml import load_model


def start_app():
    setup_logging()
    logger = logging.getLogger(__name__)

    app = FastAPI(title="ML-сервис классификации обращений пользователей")

    @app.on_event("startup")
    def startup():
        app.state.model, app.state.model_metadata = load_model()
        logger.info("Загружена одна из версий ML-модели")
        logger.info("Приложение успешно запущено")

    app.include_router(health.router)
    app.include_router(predict.router)
    app.include_router(data.router)
    app.include_router(monitor.router)
    app.middleware("http")(request_monitor)

    return app


app = start_app()