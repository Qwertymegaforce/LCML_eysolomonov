import yaml
import joblib
import pandas as pd
from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    CountVectorizer,
    HashingVectorizer
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
import re
import hashlib


def train_model(project_root: str, config_path: str, data_path: str, config: dict):
    experiment_id = get_experiment_id(config)
    experiment_config = get_experiment_config(config_path, experiment_id)
    experiment_df, sha256_df = get_experiment_df(data_path, experiment_config)
    perform_training(experiment_config, experiment_df, project_root)
    return {
        'sha256_df': sha256_df,
        'experiment_config': experiment_config
    }



def get_experiment_id(config: dict):
    return int(config['conf']['experiment_id'])


def get_experiment_config(config_path: str, experiment_id: int):
    config_location = Path(config_path) / f"experiment_{experiment_id}.yaml"

    with config_location.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    return config


def get_experiment_df(data_path: str, experiment_config: dict):
    data_location = Path(data_path) / f"dataset_{experiment_config['dataset_id']}.csv"

    sha256 = hashlib.sha256(data_location.read_bytes()).hexdigest()

    df = pd.read_csv(data_location, sep=";")
    df = df.dropna()
    df = df.drop_duplicates()
    return df, sha256


def perform_training(config: dict, df: pd.DataFrame, project_root: str):
    prepared_data = prepare_data(df, config)
    sklearn_pipeline = get_sklearn_pipeline(config)
    model_fitted = fit_model(sklearn_pipeline, prepared_data)
    save_model(model_fitted, project_root)


def prepare_data(df: pd.DataFrame, config: dict):
    if config.get('preprocess') is not None:

        if 'white-space' in config['preprocess']:
            df['text'] = df['text'].apply(lambda x: str(x).strip())
 
        if 'punctuation' in config['preprocess']:
            df["text"] = df["text"].apply(
                lambda x: re.sub(r"[^\w\s]", "", x)
            )

    return df


def get_sklearn_pipeline(config: dict) -> Pipeline:

    encoders = {
        "tf-idf": TfidfVectorizer,
        "count": CountVectorizer,
        "hashing": HashingVectorizer
    }

    models = {
        "random_forest": RandomForestClassifier,
        "logistic_regression": LogisticRegression,
        "svc": SVC
    }

    encoding_config = config["encoding"]
    model_config = config["model"]

    encoder_params = encoding_config.get("params", {}).copy()

    if "ngram_range" in encoder_params:
        encoder_params["ngram_range"] = tuple(
            encoder_params["ngram_range"]
        )

    encoder = encoders[encoding_config["name"]](
        **encoder_params
    )

    classifier = models[model_config["name"]](
        **model_config.get("params", {})
    )

    pipeline = Pipeline([
        ("encoding", encoder),
        ("classifier", classifier)
    ])

    return pipeline


def fit_model(sklearn_pipeline: Pipeline, prepared_data: pd.DataFrame):
    X = prepared_data["text"]
    y = prepared_data["label"]

    sklearn_pipeline.fit(X, y)

    return sklearn_pipeline


def save_model(model: Pipeline, project_root: str):
    project_location = Path(project_root) / "model.joblib"
    joblib.dump(model, project_location)