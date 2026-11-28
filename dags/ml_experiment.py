from pathlib import Path
from datetime import datetime

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context

from pipeline.prepare import prepare_enviroment
from pipeline.evaluate import evaluate_model
from pipeline.validate import validate_model
from pipeline.publish import publish_model


PROJECT_ROOT = "/opt/airflow"
CONFIG_PATH = "/opt/airflow/data/experiments"
DATA_PATH = "/opt/airflow/data/datasets"
EVAL_PATH = "/opt/airflow/eval"


@dag(
    dag_id="train_model",
    description="ML model training pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["ml", "training"],
)
def train_model():
    global PROJECT_ROOT, CONFIG_PATH, DATA_PATH, EVAL_PATH

    @task
    def get_config():
        context = get_current_context()
        return context["dag_run"].conf

    @task
    def prepare(root: str):
        return prepare_enviroment(root)

    @task
    def evaluate(project_root: str, config_path: str, data_path: str, config: dict):
        return evaluate_model(project_root, config_path, data_path, config)

    @task
    def validate(experiment_root: str, eval_path: str):
        return validate_model(experiment_root, eval_path)

    @task
    def publish(validation_result):
        return publish(validation_result)


    config = get_config()
    experiment_root = prepare(PROJECT_ROOT)
    evaluate(experiment_root, CONFIG_PATH, DATA_PATH, config)
    validation_result = validate(experiment_root, EVAL_PATH)
    publish(validation_result)


train_model()
