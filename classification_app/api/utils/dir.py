import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

def get_base_dir():
    base_dir = Path(__file__).resolve().parent
    data_path = base_dir / "../../../../storage/vault"
    data_path = data_path.resolve()
    return data_path


def init_counters(data_path: Path, filename: str):
    data_path.mkdir(parents=True, exist_ok=True)
    counter_path = data_path / filename

    if not counter_path.exists():
        counter_path.write_text("0")

    counter = int(counter_path.read_text())

    return counter_path, counter


def increment_counter(counter_path: Path) -> int:
    counter = int(counter_path.read_text())
    counter += 1
    counter_path.write_text(str(counter))
    return counter


def get_request_summary(log_path: str, delta: int = 24):

    start_time = datetime.now(timezone.utc) - timedelta(hours=delta)

    total_requests = 0
    total_errors = 0

    with open(log_path, "r", encoding="utf-8") as file:
        for line in file:
            try:
                record = json.loads(line)

                timestamp = datetime.fromisoformat(
                    record["time"].replace("Z", "+00:00")
                )

                if timestamp.tzinfo is None:
                    timestamp = timestamp.replace(tzinfo=timezone.utc)

                timestamp = timestamp.astimezone(timezone.utc)

                if timestamp < start_time:
                    continue

                total_requests += 1

                if record["level"] != "INFO":
                    total_errors += 1

            except (json.JSONDecodeError, KeyError, ValueError, TypeError) as e:
                print(str(e))
                continue

    return {
        "total_requests": total_requests,
        "total_errors": total_errors
    }