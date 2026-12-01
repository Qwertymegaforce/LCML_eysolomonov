
import time
import logging
import psutil
import uuid

from fastapi import Request

logger = logging.getLogger(__name__)
process = psutil.Process()


async def request_monitor(request: Request, call_next):

    if request.url.path in {"/docs", "/redoc", "/openapi.json"}:
        return await call_next(request)

    request.state.log_data = {
        "request_id": str(uuid.uuid4())
    }

    start_time = time.perf_counter()
    start_cpu = process.cpu_times()
    start_memory = process.memory_info().rss

    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    finally:
        duration = time.perf_counter() - start_time

        end_cpu = process.cpu_times()
        end_memory = process.memory_info().rss

        cpu_time = (
            (end_cpu.user - start_cpu.user)
            + (end_cpu.system - start_cpu.system)
        )

        memory_mb = end_memory / (1024 ** 2)
        memory_delta_mb = (end_memory - start_memory) / (1024 ** 2)

        cpu_percent = (
            cpu_time / duration * 100
            if duration > 0 else 0
        )

        log_data: dict = request.state.log_data.copy()
        level = log_data.pop("level", logging.INFO)

        log_data.update({
            "method": request.method,
            "path": request.url.path,
            "status_code": status_code,
            "duration_sec": round(duration, 4),
            "cpu_time_sec": round(cpu_time, 4),
            "cpu_percent": round(cpu_percent, 2),
            "memory_rss_mb": round(memory_mb, 2),
            "memory_delta_mb": round(memory_delta_mb, 2)
        })

        logger.log(
            level=level,
            msg="Запрос обработан",
            extra={"data": log_data}
        )
