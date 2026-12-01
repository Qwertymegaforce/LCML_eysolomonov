import logging
from pathlib import Path
from typing import Literal
from fastapi import HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict, ValidationError, field_validator


class ModelSwitchRequest(BaseModel):
    name: str
    version: str


class PredictRequest(BaseModel):
    texts: list[str] = Field(
        ...,
        min_length=1,
        max_length=300,
        description="Список текстовых обращений"
    )

    @field_validator("texts")
    @classmethod
    def validate_texts(cls, values):
        values = [text.strip() for text in values]

        if any(not text for text in values):
            raise ValueError("Обращения не должны быть пустыми")

        return values
    
class EncodingConfig(BaseModel):
    name: Literal["tfidf", "count"]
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


def validate_yaml_structure(decoded_yaml_file: dict, request: Request):
    try:
        config = ExperimentConfig.model_validate(decoded_yaml_file)
    except ValidationError as e:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "YamlValidationError",
            }
        })
        raise HTTPException(422, e.errors())

def validate_dataset_presence(dataset_id: int, path: Path, request: Request):
    path_to_data = path / 'datasets' / f"dataset_{dataset_id}.csv"
    
    if not path_to_data.exists():
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "DatasetIsNotPresent",
            }
        })
        raise HTTPException(400, f'Датасета с id {dataset_id} не существует.')