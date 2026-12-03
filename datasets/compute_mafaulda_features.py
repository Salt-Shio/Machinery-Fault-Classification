"""用 src 的前處理和特徵函式，算出每個檔的 31 個特徵，照 docs/spec/4-data-preparation.md「實作」寫成 CSV。

輸入：datasets/mafaulda-sound/（metadata.csv 和 .npy，由 prepare_mafaulda_sound.py 產生）
輸出：datasets/mafaulda-features/
  train.csv、test.csv                          換掉突波
  train-spikes-kept.csv、test-spikes-kept.csv  不處理突波，只減掉中位數
  每個檔一列，欄位：
    path、class、folder、speed_hz  跟 metadata.csv 相同
    outlier_count                  離群點數
    is_broken                      整檔壞掉（離群點超過全檔點數的 10%）
    band_01_db … band_30_db        相對頻帶能量（dB）
    loudness_db                    音量（dB）

處理時發出的警告（沒有點可以連線、頻帶能量低於下限）連同檔名印出來。
輸出檔已經存在時，印出新算的內容跟它是否相同，再覆寫。同一套程式重跑，內容應該完全相同。

執行（Windows）：D:\\miniconda3\\envs\\ann\\python.exe datasets\\compute_mafaulda_features.py
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

DATASETS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DATASETS_DIR.parent))

from src.features import FEATURE_COLUMNS, compute_features  # noqa: E402
from src.preprocessing import preprocess  # noqa: E402

SOUND_DIR = DATASETS_DIR / "mafaulda-sound"
OUTPUT_DIR = DATASETS_DIR / "mafaulda-features"

METADATA_COLUMNS = ["path", "class", "folder", "speed_hz"]
EXPECTED_SPLIT_COUNTS = {"train": 1557, "test": 394}
VARIANTS = {"": True, "-spikes-kept": False}  # 輸出檔名的後綴 → 要不要換掉突波
PROGRESS_INTERVAL = 200


def output_path(split: str, suffix: str) -> Path:
    return OUTPUT_DIR / f"{split}{suffix}.csv"


def file_features(signal: np.ndarray, replace_spikes: bool) -> dict:
    preprocessed = preprocess(signal, replace_spikes=replace_spikes)
    return {
        "outlier_count": preprocessed.outlier_count,
        "is_broken": preprocessed.is_broken,
        **dict(zip(FEATURE_COLUMNS, compute_features(preprocessed.signal))),
    }


def compute_split(rows: pd.DataFrame, split: str) -> dict[str, pd.DataFrame]:
    """回傳每種前處理（檔名後綴）的特徵表，列的順序同 rows。"""
    records = {suffix: [] for suffix in VARIANTS}
    for index, row in enumerate(rows[METADATA_COLUMNS].to_dict("records"), start=1):
        signal = np.load(SOUND_DIR / row["path"])
        for suffix, replace_spikes in VARIANTS.items():
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                features = file_features(signal, replace_spikes)
            for warning in caught:
                print(f"警告：{output_path(split, suffix).name}：{row['path']}：{warning.message}", file=sys.stderr)
            records[suffix].append(row | features)
        if index % PROGRESS_INTERVAL == 0 or index == len(rows):
            print(f"{split} {index}/{len(rows)}", flush=True)
    return {suffix: pd.DataFrame(records[suffix]) for suffix in VARIANTS}


def check_table(table: pd.DataFrame, rows: pd.DataFrame, name: str) -> list[str]:
    errors = []
    if not table["path"].equals(rows["path"].reset_index(drop=True)):
        errors.append(f"{name}：path 跟 metadata.csv 不一致")
    if not np.isfinite(table[FEATURE_COLUMNS].to_numpy()).all():
        errors.append(f"{name}：特徵有 NaN 或 inf")
    return errors


def normalized_text(text: str) -> str:
    # git 的 autocrlf 會改換行，比較內容時統一成 \n
    return text.replace("\r\n", "\n")


def save_csv_atomically(table: pd.DataFrame, path: Path) -> str:
    """寫入 CSV，回傳跟既有的檔案比較的結果。先寫暫存檔再改名，避免中斷時留下寫到一半的檔。"""
    text = table.to_csv(index=False, lineterminator="\n")
    if not path.exists():
        comparison = "新檔"
    elif normalized_text(path.read_bytes().decode("utf-8")) == text:
        comparison = "跟既有的檔案相同"
    else:
        comparison = "跟既有的檔案不同"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_name(path.name + ".tmp")
    temporary_path.write_bytes(text.encode("utf-8"))
    temporary_path.replace(path)
    return comparison


def main() -> None:
    metadata = pd.read_csv(SOUND_DIR / "metadata.csv")
    split_counts = metadata["split"].value_counts().to_dict()
    if split_counts != EXPECTED_SPLIT_COUNTS:
        sys.exit(f"metadata.csv 各 split 檔數 {split_counts}，預期 {EXPECTED_SPLIT_COUNTS}，停止執行")

    tables, errors = {}, []
    for split in EXPECTED_SPLIT_COUNTS:
        rows = metadata[metadata["split"] == split]
        for suffix, table in compute_split(rows, split).items():
            name = output_path(split, suffix).name
            tables[name] = table
            errors += check_table(table, rows, name)
    if errors:
        print("驗證失敗，沒有寫入任何檔案：", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)

    for name, table in tables.items():
        comparison = save_csv_atomically(table, OUTPUT_DIR / name)
        print(f"已寫入 {name}：{len(table)} 列，{comparison}")


if __name__ == "__main__":
    main()
