import pytest

test_cases = [
    ({"texts": ["Запрос-1", "Запрос-2"]}, 200),
    ({"texts": ["Запрос"] * 301}, 422),
    ({"texts": [""]}, 422),
    ({}, 422), 
]

class MockModel:
    def predict(self, data):
        return ["other"] * len(data)


@pytest.mark.parametrize("payload, expected_status", test_cases)
def test_predict(client, payload, expected_status):
    response = client.post("/predict", json=payload)

    assert response.status_code == expected_status