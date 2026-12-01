import logging
from fastapi import FastAPI
from api import predict, health, data, monitor
from api.utils.loggers import setup_logging
from middleware.default_middleware import request_monitor
from api.utils.ml import load_model


setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="ML-сервис классификации обращений пользователей")

@app.on_event("startup")
def startup():
    app.state.model, app.state.model_metadata = load_model()
    logger.info("Загружена одна из версий ML-модели")

try:
    app.include_router(health.router)
    app.include_router(predict.router)
    app.include_router(data.router)
    app.include_router(monitor.router)
    app.middleware("http")(request_monitor)
    logger.info('Приложение успешно запущено.')
except Exception:
    logger.error('Ошибка при запуске приложения.', exc_info=True)
    raise