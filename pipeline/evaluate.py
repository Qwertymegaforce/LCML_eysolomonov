import joblib
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    balanced_accuracy_score,
)
import pandas as pd
import hashlib
import numpy as np


def evaluate_model(experiment_root: str, eval_path: str, sha256_experiment_df: str, config: dict):
    experiment_dir = Path(experiment_root)
    eval_dir = Path(eval_path)

    model_path = experiment_dir / "model.joblib"
    eval_data_path = eval_dir / "eval.csv"
    test_data_path = eval_dir / "test_dataset.csv"

    sha256_test = hashlib.sha256(test_data_path.read_bytes()).hexdigest()
    sha256_eval = hashlib.sha256(eval_data_path.read_bytes()).hexdigest()

    model = joblib.load(model_path)
    test_df = pd.read_csv(test_data_path, sep=";")
    eval_df = pd.read_csv(eval_data_path, sep=";")

    results_test = get_test_results(model, test_df)
    abv_acc, inv_acc = get_eval_results(model, eval_df)

    return {
        "config": config,
        "data": {
            'sha256_experiment': sha256_experiment_df,
            'sha256_test': sha256_test,
            'sha256_eval': sha256_eval
        },
        "test": results_test,
        "eval": {
            'abv_acc': abv_acc,
            'inv_acc': inv_acc
        }
    } 


def get_eval_results(model, eval_df: pd.DataFrame):
    ambvivalent_cases_acc = get_result_for_ambvivalent_cases(model, eval_df)
    invalid_cases_acc = get_result_for_invalid_cases(model, eval_df)
    return ambvivalent_cases_acc, invalid_cases_acc


def get_result_for_ambvivalent_cases(model, eval_df: pd.DataFrame):
    eval_df_piece = eval_df[eval_df['type'] == "ambivalent"].copy()
    X_test = eval_df_piece["text"].astype(str)
    y_pred = model.predict(X_test)
    eval_df_piece['preds'] = y_pred
    eval_df_piece["is_correct"] = np.fromiter(
        (
            pred in categories
            for pred, categories in zip(
                eval_df_piece["preds"],
                eval_df_piece["categories"]
            )
        ),
        dtype=bool
    )

    return float(eval_df_piece["is_correct"].mean())



def get_result_for_invalid_cases(model, eval_df: pd.DataFrame):
    eval_df_piece = eval_df[eval_df['type'] == "invalid"].copy()
    X_test = eval_df_piece["text"].astype(str)
    y_pred = model.predict(X_test)
    eval_df_piece['preds'] = y_pred
    eval_df_piece["is_correct"] = np.fromiter(
        (
            pred in categories
            for pred, categories in zip(
                eval_df_piece["preds"],
                eval_df_piece["categories"]
            )
        ),
        dtype=bool
    )

    return float(eval_df_piece["is_correct"].mean())


def get_test_results(model, test_df: pd.DataFrame):
    X_test = test_df["text"].astype(str)
    y_test = test_df["label"]

    y_pred = model.predict(X_test)
    metrics = {
        "macro_f1": float(f1_score(y_test, y_pred, average="macro")),
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "weighted_f1": float(f1_score(y_test, y_pred, average="weighted")),
        "macro_precision": float(precision_score(y_test, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_test, y_pred, average="macro", zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, y_pred)),
    }

    return metrics


# import mlflow
# import mlflow.sklearn

# with mlflow.start_run():
#     # Параметры
#     mlflow.log_params(config.model.params)
#     mlflow.log_param("model_name", config.model.name)
#     mlflow.log_param("encoding_name", config.encoding.name)

#     # Обучение
#     pipeline.fit(X_train, y_train)

#     # Метрики
#     mlflow.log_metrics({
#         "train_accuracy": train_accuracy,
#         "train_f1": train_f1,
#     })

#     # Модель
#     mlflow.sklearn.log_model(
#         pipeline,
#         name="model",
#     )

#     # Артефакты
#     mlflow.log_artifact("environment.json")
#     mlflow.log_artifact("config.yaml")

# def get_test_results(model, test_df: pd.DataFrame, experiment_dir: Path):
#     X_test = test_df.drop(columns=["label"])
#     y_test = test_df["label"]

#     y_pred = model.predict(X_test)

#     macro_f1 = f1_score(y_test, y_pred, average="macro")
#     metrics = {"macro_f1": macro_f1}

#     return metrics