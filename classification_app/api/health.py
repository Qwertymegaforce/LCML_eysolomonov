from fastapi import APIRouter, Request
import logging

router = APIRouter(tags=["Health"])

@router.get("/health")
def health_check(request: Request):
    request.state.log_data.update({
        "level": logging.INFO,
        "source_file": __file__,
        "source_function": "health_check"
    })
    return {"status": "ok"}