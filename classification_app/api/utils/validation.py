import io
import yaml
import pandas as pd
from pathlib import Path
from fastapi import UploadFile


def file_is_not_in_csv_extension(file: UploadFile):
    return True if (not file.filename or not file.filename.lower().endswith(".csv")) else False


async def get_df_from_file(file: UploadFile):
    content = await file.read()
    df = pd.read_csv(io.BytesIO(content), sep=";")
    return content, df


async def get_config_from_yaml(file: UploadFile):
    content = await file.read()
    config = yaml.safe_load(content)
    return content, config


def get_missing_cols(df: pd.DataFrame):
    required_cols = {"text", "label"}
    missing_cols = required_cols - set(df.columns)
    return missing_cols


def get_df_classes(df: pd.DataFrame):
    required_classes = {"account", "payment", "technical", "other"}
    present_classes = set(df["label"].unique())

    return present_classes, required_classes


def save_data(save_dir: Path, content: bytes):
    save_dir.parent.mkdir(parents=True, exist_ok=True)
    save_dir.write_bytes(content)