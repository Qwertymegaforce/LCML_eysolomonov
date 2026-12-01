import logging
import json
from pathlib import Path

class JsonFormatter(logging.Formatter):

    def format(self, record):

        log = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "data": getattr(record, "data", {})
        }

        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)

        return json.dumps(log, ensure_ascii=False)


def setup_logging():
    LOG_DIR = Path("logs")
    LOG_DIR.mkdir(exist_ok=True)

    file_handler = logging.FileHandler(
        LOG_DIR / "project.jsonl",
        encoding="utf-8"
    )
    formatter = JsonFormatter()
    file_handler.setFormatter(formatter)

    logging.basicConfig(
        level=logging.INFO,
        handlers=[file_handler]
    )

