import mlflow
import os
from importlib.metadata import distributions
import platform


def validate_eval_results(evaluation_result: dict):
    test_gate_passed = thresholds_passed_test(evaluation_result)
    eval_gate_passed = eval_thresholds_passed(evaluation_result)

    with mlflow.start_run(run_name=evaluation_result['config']['experiment_name']) as run:
        run_id = run.info.run_id

        for test_metric in evaluation_result['test']:
            mlflow.log_metric(f"test_{test_metric}", evaluation_result['test'][test_metric])

        mlflow.set_tag(
            "test_status",
            "PASSED" if test_gate_passed else "FAILED"
        )

        for eval_metric in evaluation_result['eval']:
            mlflow.log_metric(f"eval_{eval_metric}", evaluation_result['eval'][eval_metric])

        mlflow.set_tag(
            "eval_status",
            "PASSED" if eval_gate_passed else "FAILED"
        )

        mlflow.log_param("experiment_data_sha256", evaluation_result['data']['sha256_experiment'])
        mlflow.log_param("test_data_sha256", evaluation_result['data']['sha256_test'])
        mlflow.log_param("eval_data_sha256", evaluation_result['data']['sha256_eval'])

        mlflow.log_dict(
            evaluation_result['config'],
            artifact_file="experiment_config.json"
        )

        commit_hash = os.getenv("GIT_COMMIT")
        mlflow.set_tag("git_commit", commit_hash)

        packages = get_installed_packages()
        mlflow.log_dict(
            packages,
            artifact_file="environment/packages.json"
        )

        python_version = platform.python_version()
        mlflow.set_tag("python_version", python_version)

    return {
        'status': True if (test_gate_passed and eval_gate_passed) else False,
        'run_id': run_id
    }


def get_installed_packages() -> dict:
    return {
        dist.metadata["Name"]: dist.version
        for dist in distributions()
        if dist.metadata["Name"]
    }



def thresholds_passed_test(evaluation_result: dict):
    macro_f1 = evaluation_result['test']['macro_f1']
    acc = evaluation_result['test']['accuracy']

    if macro_f1 < 0.7 or acc < 0.7: return False

    return True


def eval_thresholds_passed(evaluation_result: dict):
    abv_acc = evaluation_result['eval']['abv_acc'] 
    inv_acc = evaluation_result['eval']['inv_acc']

    if abv_acc < 0.8 or inv_acc < 0.3: return False

    return True
