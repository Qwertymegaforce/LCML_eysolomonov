import os
import mlflow
import logging
import mlflow.pyfunc
from mlflow.tracking import MlflowClient



logger = logging.getLogger(__name__)

class MockModel:
    def predict(self, data):
        return ["other"] * len(data)


def load_model():
    try:
        model_name = 'text-classifier'
        model_alias = 'champion'

        tracking_uri = os.getenv("MLFLOW_TRACKING_URI")

        if tracking_uri:
            mlflow.set_tracking_uri(tracking_uri)

        model_uri = f"models:/{model_name}@{model_alias}"
        model = mlflow.pyfunc.load_model(model_uri)

        client = MlflowClient()

        model_version = client.get_model_version_by_alias(
            name="text-classifier",
            alias="champion"
        )

        model_version = {
            "name": model_version.name,
            "version": model_version.version,
        }

        logger.info(f"Модель успешно загружена: name={model_name}, alias={model_alias}")
    except Exception:
        logger.error(f"Не удалось загрузить модель: name={model_name}, alias={model_alias}", exc_info=True)
        logger.warning(f"Используется модель-заглушка")
        model = MockModel()
        model_version = {
            "name": 'mock-model',
            'version': 'nan'
        }

    return model, model_version


def load_different_model(name: str, version: str):
    model = mlflow.pyfunc.load_model(
        f"models:/{name}/{version}"
    )

    client = MlflowClient()
    model_version = client.get_model_version(
        name=name,
        version=version
    )

    metadata = {
        "name": name,
        "version": version,
        "run_id": model_version.run_id,
    }

    return model, metadata


def switch_model(app, name: str, version: str):
    model, metadata = load_different_model(name, version)

    app.state.model = model
    app.state.model_metadata = metadata

    return metadata