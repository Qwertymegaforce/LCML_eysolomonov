import logging
import pandas as pd
from fastapi import APIRouter, Request, HTTPException
from classification_app.api.utils.typing import PredictRequest, ModelSwitchRequest
from classification_app.api.utils.ml import switch_model


router = APIRouter(tags=["Predict"])


@router.post("/predict")
async def predict(payload: PredictRequest, request: Request):
    request.state.log_data.update({
        "source_file": __file__,
        "source_function": "predict"
    })

    try:
        model = request.app.state.model
        metadata = request.app.state.model_metadata

        data = pd.DataFrame({
            "text": payload.texts
        })

        predictions = model.predict(data['text'].astype(str))
        predictions = list(predictions)

        result = {
            "predictions": predictions,
            'metadata': metadata
        }

        request.state.log_data.update({**result, 'level': logging.INFO})

        return result

    except Exception as e:
        request.state.log_data.update({
            'level': logging.ERROR,
            'error_trace': str(e)
        })
        raise HTTPException(503, 'Ошибка получения предсказаний!')



@router.post("/switch-model")
async def switch_model_endpoint(payload: ModelSwitchRequest, request: Request):
    request.state.log_data.update({
        "source_file": __file__,
        "source_function": "switch_model_endpoint"
    })

    try:
        metadata = switch_model(
            app=request.app,
            name=payload.name,
            version=payload.version
        )

        result = {
            "status": "success",
            "model": metadata
        }

        request.state.log_data.update({**result, 'level': logging.INFO})

        return result

    except Exception as e:
        request.state.log_data.update({
            'level': logging.ERROR,
            'error_trace': str(e)
        })
        raise HTTPException(
            status_code=400,
            detail=f"Не удалось переключить модель: {str(e)}"
        ) from e