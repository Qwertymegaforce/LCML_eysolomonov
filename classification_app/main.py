from fastapi import FastAPI
from classification_app.api import predict, health, version, experiment, data


app = FastAPI(title="ML-сервис классификации обращений пользователей")


app.include_router(health.router)
app.include_router(predict.router)
app.include_router(version.router)
app.include_router(experiment.router)
app.include_router(data.router)
