from pathlib import Path

def prepare_enviroment(path: str):
    project_root = Path(path) / "experiment"
    project_root.mkdir(exist_ok=True)
    return str(project_root)