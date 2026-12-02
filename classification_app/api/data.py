import yaml
import logging
from fastapi import APIRouter, UploadFile, HTTPException, Request
from classification_app.api.utils.typing import validate_yaml_structure, validate_dataset_presence
from classification_app.api.utils.dir import get_base_dir, init_counters, increment_counter
from classification_app.api.utils.validation import (
    file_is_not_in_csv_extension,
    get_df_from_file,
    get_config_from_yaml,
    get_missing_cols,
    get_df_classes,
    save_data
)

router = APIRouter(tags=["Data"])

BASE_DIR = get_base_dir()

counter_path_dataset, counter_dataset = init_counters(BASE_DIR, "counter_dataset.txt")
counter_path_experiment, counter_experiment = init_counters(BASE_DIR, "counter_experiment.txt")


@router.post("/upload-df")
async def upload_dataset(request: Request, file: UploadFile):
    global counter_dataset, counter_path_dataset, BASE_DIR

    request.state.log_data.update({
        "source_file": __file__,
        "source_function": "upload_dataset"
    })

    if file_is_not_in_csv_extension(file):
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "NotCSVDfExtension",
            }
        })
        raise HTTPException(400, "Поддерживаются только .csv-файлы!")

    try: 
        content, df = await get_df_from_file(file)
    except:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "NotReadableDf",
            }
        })
        raise HTTPException(400, "Невозможно прочитать предоставленный файл!")

    if df.empty: 
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "EmptyDf",
            }
        })
        raise HTTPException(400, "Датасет не содержит данных!")

    missing_cols = get_missing_cols(df)

    if missing_cols:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "MissingColumnsError",
                "details": {
                    "missing_columns": missing_cols
                }
            }
        })
        raise HTTPException(400, "Отсутствует один или несколько необходимых столбцов!")

    present_classes, required_classes = get_df_classes(df)

    if present_classes != required_classes:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "WrongClasses",
                "details": {
                    "present_classes": present_classes
                }
            }
        })
        raise HTTPException(
            400,
            detail=(
                f"Некорректные классы. "
                f"Отсутствуют: {required_classes - present_classes}. "
                f"Лишние: {present_classes - required_classes}."
            )
        )

    save_data(
        save_dir=(BASE_DIR / 'datasets' / f'dataset_{counter_dataset}.csv'),
        content=content
    )

    new_counter = increment_counter(counter_path_dataset)
    counter_dataset = new_counter

    request.state.log_data.update({"level": logging.INFO, 'dataset_id': new_counter - 1})

    return {"dataset_id": new_counter - 1}


@router.post("/updload-experiment")
async def upload_experiment(request: Request, file: UploadFile):
    global counter_experiment, counter_path_experiment, BASE_DIR

    request.state.log_data.update({
        "source_file": __file__,
        "source_function": "upload_dataset"
    })

    try:
        content, config = await get_config_from_yaml(file)
    except yaml.YAMLError as e:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "NotReadableYaml",
            }
        })    
        raise HTTPException(400, f"Невозможно прочитать YAML: {e}")
    except:
        request.state.log_data.update({
            "level": logging.WARNING,
            "error": {
                "type": "UnknownYamlReadingError",
            }
        })
        raise HTTPException(400, f"Неизвестная ошибка при чтении файла!")

    validate_yaml_structure(config, request)
    validate_dataset_presence(config['dataset_id'], BASE_DIR, request)

    save_data(
        save_dir=BASE_DIR / "experiments" / f"experiment_{counter_experiment}.yaml",
        content=content
    )

    new_counter = increment_counter(counter_path_experiment)
    counter_experiment = new_counter

    request.state.log_data.update({"level": logging.INFO, 'experiment_id': new_counter - 1})

    return {"experiment_id": new_counter - 1}
