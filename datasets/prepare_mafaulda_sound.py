"""從 MAFAULDA 原始 CSV 抽出麥克風訊號，照 docs/spec/2-data.md「切 test set」分成 train、test。

輸入：datasets/mafaulda/（原始資料，不會被修改）
輸出：datasets/mafaulda-sound/
  train/、test/   資料夾結構跟原始資料相同，.csv 換成 .npy（250,000 點，float32）
  metadata.csv    每個檔案一列，欄位：
    path      相對於 datasets/mafaulda-sound/，例如 train/imbalance/10g/13.9264.npy
    split     train 或 test
    class     類別，最上層資料夾
    folder    最底層資料夾，例如 imbalance/10g
    speed_hz  轉速（Hz），取自檔名

切法：42 個最底層資料夾，每個各自隨機抽 round(20% × 檔數) 個檔案當 test，隨機種子 42。
metadata.csv 已經存在時，新切的結果必須跟它相同，否則停止，不寫任何檔案。

執行（Windows）：D:\\miniconda3\\envs\\ann\\python.exe datasets\\prepare_mafaulda_sound.py
"""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

DATASETS_DIR = Path(__file__).resolve().parent
SOURCE_DIR = DATASETS_DIR / "mafaulda"
OUTPUT_DIR = DATASETS_DIR / "mafaulda-sound"
METADATA_PATH = OUTPUT_DIR / "metadata.csv"

MICROPHONE_COLUMN = 7  # 0-based，原始 CSV 的第 8 欄
EXPECTED_SAMPLES = 250_000
EXPECTED_FILE_COUNT = 1951
EXPECTED_FOLDER_COUNT = 42
EXPECTED_SPLIT_COUNTS = {"train": 1557, "test": 394}
TEST_FRACTION = 0.2
RANDOM_SEED = 42
FLOAT32_RELATIVE_PRECISION = 2.0 ** -24  # float32 捨入的最大相對誤差
PROGRESS_INTERVAL = 200


def folder_of(relative_csv: str) -> str:
    # imbalance/10g/13.9264.csv → imbalance/10g
    return relative_csv.rsplit("/", 1)[0]


def count_test_files(n_files: int) -> int:
    return round(TEST_FRACTION * n_files)


def assign_splits(relative_csvs: list[str]) -> pd.DataFrame:
    """每個最底層資料夾各自隨機抽 count_test_files(檔數) 個當 test，其餘是 train。"""
    files_by_folder = defaultdict(list)
    for relative_csv in relative_csvs:
        files_by_folder[folder_of(relative_csv)].append(relative_csv)

    rng = np.random.default_rng(RANDOM_SEED)
    rows = []
    for folder in sorted(files_by_folder):
        files = sorted(files_by_folder[folder])
        test_positions = set(rng.choice(len(files), size=count_test_files(len(files)), replace=False).tolist())
        for position, relative_csv in enumerate(files):
            split = "test" if position in test_positions else "train"
            rows.append({
                "path": f"{split}/{Path(relative_csv).with_suffix('.npy').as_posix()}",
                "split": split,
                "class": relative_csv.split("/", 1)[0],
                "folder": folder,
                "speed_hz": float(Path(relative_csv).stem),
            })
    return pd.DataFrame(rows).sort_values("path", ignore_index=True)


def source_csv_of(folder: str, npy_path: str) -> str:
    # imbalance/10g、train/imbalance/10g/13.9264.npy → imbalance/10g/13.9264.csv
    return f"{folder}/{Path(npy_path).stem}.csv"


def read_microphone_signal(csv_path: Path) -> tuple[np.ndarray, float]:
    """回傳 float32 訊號，以及轉成 float32 前後的最大相對誤差。"""
    original = (
        pd.read_csv(csv_path, header=None, usecols=[MICROPHONE_COLUMN])
        .iloc[:, 0]
        .to_numpy(dtype=np.float64)
    )
    if original.shape != (EXPECTED_SAMPLES,):
        raise ValueError(f"點數不是 {EXPECTED_SAMPLES}（實際 {original.shape}）：{csv_path}")
    if not np.isfinite(original).all():
        raise ValueError(f"含有 NaN 或 inf：{csv_path}")

    signal = original.astype(np.float32)
    nonzero = original != 0
    if (signal[~nonzero] != 0).any():
        raise ValueError(f"原本是 0 的點轉成 float32 後不是 0：{csv_path}")
    relative_error = np.abs(signal[nonzero].astype(np.float64) - original[nonzero]) / np.abs(original[nonzero])
    return signal, float(relative_error.max(initial=0.0))


def save_npy_atomically(signal: np.ndarray, npy_path: Path) -> None:
    """先寫暫存檔再改名，避免中斷時留下寫到一半的 .npy。"""
    npy_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = npy_path.with_name(npy_path.name + ".tmp")
    with open(temporary_path, "wb") as file:
        np.save(file, signal)
    temporary_path.replace(npy_path)


def check_split(metadata: pd.DataFrame, relative_csvs: list[str]) -> list[str]:
    errors = []

    source_of_rows = [source_csv_of(folder, path) for folder, path in zip(metadata["folder"], metadata["path"])]
    if len(source_of_rows) != len(set(source_of_rows)):
        errors.append("有原始檔案同時出現在 train 和 test，或出現兩次")
    if set(source_of_rows) != set(relative_csvs):
        errors.append("train 加 test 不等於全部的原始檔案")

    folder_sizes = metadata.groupby("folder").size()
    folder_tests = metadata[metadata["split"] == "test"].groupby("folder").size().reindex(folder_sizes.index, fill_value=0)
    for folder, n_files in folder_sizes.items():
        if folder_tests[folder] != count_test_files(n_files):
            errors.append(f"{folder}：test {folder_tests[folder]} 個，應為 round(20% × {n_files}) = {count_test_files(n_files)}")

    split_counts = metadata["split"].value_counts().to_dict()
    if split_counts != EXPECTED_SPLIT_COUNTS:
        errors.append(f"各 split 檔數 {split_counts}，預期 {EXPECTED_SPLIT_COUNTS}")
    return errors


def check_output_files(metadata: pd.DataFrame) -> list[str]:
    errors = []

    output_npys = {path.relative_to(OUTPUT_DIR).as_posix() for path in OUTPUT_DIR.rglob("*.npy")}
    listed_npys = set(metadata["path"])
    if output_npys - listed_npys:
        errors.append(f"輸出資料夾有 metadata 沒列的檔案：{sorted(output_npys - listed_npys)[:10]}")
    if listed_npys - output_npys:
        errors.append(f"metadata 列的檔案不存在：{sorted(listed_npys - output_npys)[:10]}")
    leftover_temporary = sorted(path.name for path in OUTPUT_DIR.rglob("*.tmp"))
    if leftover_temporary:
        errors.append(f"有寫到一半的暫存檔：{leftover_temporary[:10]}")

    for relative_path in sorted(output_npys & listed_npys):
        signal = np.load(OUTPUT_DIR / relative_path, mmap_mode="r")
        if signal.shape != (EXPECTED_SAMPLES,) or signal.dtype != np.float32:
            errors.append(f"{relative_path}：shape {signal.shape}、dtype {signal.dtype}")
    return errors


def stop_if_errors(errors: list[str]) -> None:
    if errors:
        print("驗證失敗：", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)


def print_summary(metadata: pd.DataFrame) -> None:
    print("\n各類、各 split 的檔數：")
    print(pd.crosstab(metadata["class"], metadata["split"], margins=True, margins_name="合計").to_string())

    print("\n各 split 的轉速（Hz）：")
    speed_quantiles = metadata.groupby("split")["speed_hz"].quantile([0, 0.25, 0.5, 0.75, 1]).unstack()
    speed_quantiles.columns = ["最小", "25%", "中位數", "75%", "最大"]
    print(speed_quantiles.round(2).to_string())


def main() -> None:
    relative_csvs = sorted(path.relative_to(SOURCE_DIR).as_posix() for path in SOURCE_DIR.rglob("*.csv"))
    n_folders = len({folder_of(relative_csv) for relative_csv in relative_csvs})
    if len(relative_csvs) != EXPECTED_FILE_COUNT or n_folders != EXPECTED_FOLDER_COUNT:
        sys.exit(f"原始 CSV {len(relative_csvs)} 個、{n_folders} 個資料夾，"
                 f"預期 {EXPECTED_FILE_COUNT} 個、{EXPECTED_FOLDER_COUNT} 個，停止執行")

    metadata = assign_splits(relative_csvs)
    errors = check_split(metadata, relative_csvs)
    if not metadata.equals(assign_splits(relative_csvs)):
        errors.append("同一個種子切兩次，結果不同")
    if METADATA_PATH.exists():
        existing = pd.read_csv(METADATA_PATH)
        if not existing[["path", "split"]].equals(metadata[["path", "split"]]):
            errors.append(f"新切的結果跟既有的 {METADATA_PATH.name} 不同。要重切的話，先確認原因再刪掉它")
    stop_if_errors(errors)
    print("切分驗證通過：每個資料夾的 test 檔數都是 round(20% × 檔數)，train、test 不重疊，同一個種子切兩次結果相同")

    max_relative_error = 0.0
    for index, row in enumerate(metadata.itertuples(index=False), start=1):
        signal, relative_error = read_microphone_signal(SOURCE_DIR / source_csv_of(row.folder, row.path))
        max_relative_error = max(max_relative_error, relative_error)
        save_npy_atomically(signal, OUTPUT_DIR / row.path)
        if index % PROGRESS_INTERVAL == 0 or index == len(metadata):
            print(f"{index}/{len(metadata)}  {row.path}", flush=True)

    metadata.to_csv(METADATA_PATH, index=False)
    print(f"已寫入 {METADATA_PATH}")

    errors = check_output_files(metadata)
    if max_relative_error > FLOAT32_RELATIVE_PRECISION:
        errors.append(f"轉成 float32 的最大相對誤差 {max_relative_error:.3e}，超過 2^-24 = {FLOAT32_RELATIVE_PRECISION:.3e}")
    stop_if_errors(errors)
    print(f"輸出驗證通過：{len(metadata)} 個 .npy 跟 metadata 一致，全部 {EXPECTED_SAMPLES} 點 float32、沒有 NaN 或 inf；"
          f"轉成 float32 的最大相對誤差 {max_relative_error:.3e}（上限 2^-24 = {FLOAT32_RELATIVE_PRECISION:.3e}）")

    print_summary(metadata)


if __name__ == "__main__":
    main()
