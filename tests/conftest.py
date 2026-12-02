import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from classification_app.main import start_app



class MockModel:
    def predict(self, data):
        return ["other"] * len(data)


@pytest.fixture
def client():
    async def mock_request_monitor(request, call_next):
        request.state.log_data = {}
        return await call_next(request)

    with (
        patch("classification_app.main.setup_logging"),
        patch("classification_app.main.request_monitor", mock_request_monitor),
        patch(
            "classification_app.main.load_model",
            return_value=(
                MockModel(),
                {"name": "mock-model", "version": "test"}
            )
        )
    ):
        app = start_app()

        with TestClient(app) as client:
            yield client