from pathlib import Path


def get_base_dir():
    base_dir = Path(__file__).resolve().parent
    data_path = base_dir / "../../../../storage/vault"
    data_path = data_path.resolve()
    return data_path


def init_counters(data_path: Path, filename: str):
    counter_path = data_path / filename

    if not counter_path.exists(): 
        counter_path.write_text("0")

    counter = int(counter_path.read_text())

    return counter_path, counter