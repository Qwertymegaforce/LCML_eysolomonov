import logging
from fastapi import APIRouter, Request, Query, HTTPException
from classification_app.api.utils.dir import get_request_summary


router = APIRouter(tags=["Monitor"])
LOG_PATH = './logs/project.jsonl'

@router.get("/monitor/requests")
async def request_summary(
    request: Request,
    delta: int = Query(default=24, ge=1, le=720)
):
    request.state.log_data.update({
        "source_file": __file__,
        "source_function": "request_summary"
    })

    try:
        request.state.log_data.update({'level': logging.INFO})
        return get_request_summary(
            log_path=LOG_PATH,
            delta=delta
        )
    except Exception as e:
        request.state.log_data.update({'level': logging.ERROR, 'error_trace': str(e)})
        raise HTTPException(400, 'Ошибка получения статистики!')