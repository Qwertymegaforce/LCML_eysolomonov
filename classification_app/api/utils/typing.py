from pathlib import Path
from typing import Literal
from fastapi import HTTPException
from pydantic import BaseModel, Field, ConfigDict, ValidationError


class EncodingConfig(BaseModel):
    type: Literal["tfidf", "count"]
    params: dict = Field(default_factory=dict)


class ModelConfig(BaseModel):
    name: Literal[
        "random_forest",
        "logistic_regression",
        "svc"
    ]
    params: dict = Field(default_factory=dict)


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset_id: int
    experiment_name: str
    preprocess: list[str]
    encoding: EncodingConfig
    model: ModelConfig


def validate_yaml_structure(decoded_yaml_file: dict):
    try:
        config = ExperimentConfig.model_validate(decoded_yaml_file)
    except ValidationError as e:
        raise HTTPException(422, e.errors())

def validate_dataset_presence(dataset_id: int, path: Path):
    path_to_data = path / 'datasets' / f"dataset_{dataset_id}.csv"
    
    if not path_to_data.exists():
        raise HTTPException(400, f'Датасета с id {dataset_id} не существует.')