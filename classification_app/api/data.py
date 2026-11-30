import yaml
from fastapi import APIRouter, UploadFile, HTTPException
from .utils.typing import validate_yaml_structure, validate_dataset_presence
from .utils.dir import get_base_dir, init_counters
from .utils.validation import (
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
async def upload_dataset(file: UploadFile):
    global counter_dataset, counter_path_dataset, BASE_DIR

    if file_is_not_in_csv_extension(file):
        raise HTTPException(400, "Поддерживаются только .csv-файлы!")

    try: 
        content, df = await get_df_from_file(file)
    except: 
        raise HTTPException(400, "Невозможно прочитать предоставленный файл!")

    if df.empty: 
        raise HTTPException(400, "Датасет не содержит данных!")

    missing_cols = get_missing_cols(df)

    if missing_cols: 
        raise HTTPException(400, "Отсутствует один или несколько необъодимых столбцов!")

    present_classes, required_classes = get_df_classes(df)

    if present_classes != required_classes:
        raise HTTPException(
            400,
            detail=(
                f"Некорректные классы. "
                f"Отсутствуют: {required_classes - present_classes}. "
                f"Лишние: {present_classes - required_classes}."
            )
        )

    save_data(
        save_dir=(BASE_DIR / 'datasets' / f'dataset_{counter_dataset}'),
        content=content
    )

    counter_dataset += 1
    counter_path_dataset.write_text(str(counter_dataset))

    return {"dataset_id": counter_dataset - 1}


@router.post("/updload-experiment")
async def upload_experiment(file: UploadFile):
    global counter_experiment, counter_path_experiment, BASE_DIR

    try:
        content, config = await get_config_from_yaml(file)
    except yaml.YAMLError as e:
        raise HTTPException(400, f"Невозможно прочитать YAML: {e}")
    except:
        raise HTTPException(400, f"Неизвестная ошибка при чтении файла!")

    validate_yaml_structure(config)
    validate_dataset_presence(config['dataset_id'], BASE_DIR)

    save_data(
        save_dir=BASE_DIR / "experiments" / f"experiment_{counter_experiment}.yaml",
        content=content
    )

    counter_experiment += 1
    counter_path_dataset.write_text(str(counter_experiment))

    return {"experiment_id": counter_experiment - 1}