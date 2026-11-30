from pathlib import Path
from datetime import datetime
import shutil

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context
from airflow.models.baseoperator import chain
from airflow.utils.trigger_rule import TriggerRule

from pipeline.prepare import prepare_enviroment
from pipeline.train import train_model
from pipeline.evaluate import evaluate_model
from pipeline.validate import validate_eval_results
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
def full_pipeline():
    @task
    def get_config() -> dict:
        context = get_current_context()
        config = context["dag_run"].conf or {}

        if not config:
            raise ValueError("Пожалуйста, предоставьте конфигурацию эксперимента!")

        return config

    @task
    def prepare(root: str):
        return prepare_enviroment(root)

    @task(multiple_outputs=True)
    def train(project_root: str, config_path: str, data_path: str, config: dict):
        return train_model(project_root, config_path, data_path, config)

    @task
    def evaluate(experiment_root: str, eval_path: str, sha256_experiment_df: str, config: dict):
        return evaluate_model(experiment_root, eval_path, sha256_experiment_df, config)

    @task(multiple_outputs=True)
    def validate(evaluation_result: dict):
        return validate_eval_results(evaluation_result)

    @task.branch
    def choose_next_step(is_valid: bool):
        if is_valid:
            return "publish"
        return "skip_publish"

    @task
    def publish(experiment_root: str, mlflow_run_id: str):
        return publish_model(experiment_root, mlflow_run_id)

    @task
    def skip_publish():
        pass

    @task(trigger_rule=TriggerRule.ALL_DONE)
    def clear_dir(experiment_root: str):
        experiment_dir = Path(experiment_root)

        for item in experiment_dir.iterdir():
            if item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
            else:
                item.unlink()


    config_task = get_config()
    prepare_task = prepare(PROJECT_ROOT)

    train_task = train(
        prepare_task,
        CONFIG_PATH,
        DATA_PATH,
        config_task
    )

    evaluate_task = evaluate(
        prepare_task,
        EVAL_PATH,
        train_task['sha256_df'],
        train_task['experiment_config']
    )

    validate_task = validate(evaluate_task)

    branch_task = choose_next_step(validate_task['status'])

    publish_task = publish(prepare_task, validate_task['run_id'])
    skip_task = skip_publish()

    cleanup_task = clear_dir(prepare_task)

    chain(
        config_task,
        prepare_task,
        train_task,
        evaluate_task,
        validate_task,
        branch_task
    )

    chain(
        branch_task,
        [publish_task, skip_task],
        cleanup_task
    )

full_pipeline()
