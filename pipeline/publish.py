from pathlib import Path
import joblib
import mlflow.sklearn as mlflow_sklearn
import mlflow


def publish_model(experiment_root: str, run_id):
    experiment_dir = Path(experiment_root)
    model_path = experiment_dir / "model.joblib"
    model = joblib.load(model_path)

    with mlflow.start_run(run_id=run_id):

        model_info = mlflow_sklearn.log_model(
            sk_model=model,
            name="model",
            registered_model_name="text-classifier",
            skops_trusted_types=[
                "scipy.sparse._csr.csr_matrix"
            ]
        )

        result = {
            "model_uri": model_info.model_uri,
            "run_id": model_info.run_id,
            "model_version": model_info.registered_model_version,
        }

    return result