import io
import yaml
import requests
import pandas as pd
from pathlib import Path
from classification_app.api.utils.typing import validate_yaml_structure, validate_dataset_presence
from fastapi import APIRouter, UploadFile, HTTPException


router = APIRouter(tags=["Data"])

BASE_DIR = Path(__file__).resolve().parent

data_path = BASE_DIR / "../../../storage/vault"
data_path = data_path.resolve()

data_path.mkdir(parents=True, exist_ok=True)

counter_path_dataset = data_path / "counter_dataset.txt"
counter_path_experiment = data_path / "counter_experiment.txt"

if not counter_path_dataset.exists(): counter_path_dataset.write_text("0")
if not counter_path_experiment.exists(): counter_path_experiment.write_text("0")

counter_dataset = int(counter_path_dataset.read_text())
counter_experiment = int(counter_path_experiment.read_text())


@router.post("/upload-df")
async def upload_dataset(file: UploadFile):
    global counter_dataset

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Поддерживаются только CSV-файлы!")

    try:
        content = await file.read()
        df = pd.read_csv(io.BytesIO(content), sep=";")
    except:
        raise HTTPException(400, "Невозможно прочитать предоставленный файл!")

    required_cols = {"text", "label"}
    missing_cols = required_cols - set(df.columns)

    if missing_cols: raise HTTPException(400, f"Отсутствуют необходимые столбцы: {missing_cols}")

    if df.empty: raise HTTPException(400, "Датасет не содержит данных!")

    required_classes = {"account", "payment", "technical", "other"}
    present_classes = set(df["label"].unique())

    if present_classes != required_classes:
        raise HTTPException(
            400,
            detail=(
                f"Некорректные классы. "
                f"Отсутствуют: {required_classes - present_classes}. "
                f"Лишние: {present_classes - required_classes}."
            )
        )

    dataset_id = counter_dataset
    file_path = data_path / "datasets" / f"dataset_{dataset_id}.csv"

    file_path.write_bytes(content)

    counter_dataset += 1
    counter_path_dataset.write_text(str(counter_dataset))

    return {"dataset_id": dataset_id}


@router.post("/updload-experiment")
async def upload_experiment(file: UploadFile):
    global counter_experiment

    try:
        content = await file.read()
        config = yaml.safe_load(content)
    except yaml.YAMLError as e:
        raise HTTPException(400, f"Невозможно прочитать YAML: {e}")

    validate_yaml_structure(config)
    validate_dataset_presence(config['dataset_id'], data_path)

    experiment_id = counter_experiment
    file_path = data_path / "datasets" / f"experiment_{experiment_id}.yaml"

    file_path.write_bytes(content)
    counter_experiment += 1
    counter_path_dataset.write_text(str(counter_experiment))

    response = requests.post(
        "http://airflow:8080/api/v1/dags/ml_experiment/dagRuns",
        json={
            "conf": {
                "experiment_id": counter_experiment - 1
            }
        },
        auth=("admin", "your_password")
    )

    response.raise_for_status()
    result = response.json()

    return {"experiment_id": experiment_id}