"""從 MAFAULDA 原始 CSV 抽出麥克風訊號（第 8 欄），存成 .npy 並產生 metadata.csv。

一次性腳本。
輸入：datasets/mafaulda/（原始資料，不會被修改）
輸出：datasets/mafaulda-sound/（資料夾結構與原始資料相同，.csv 換成 .npy）

執行（Linux / WSL）：/home/salt/.conda/envs/ML/bin/python datasets/extract_mafaulda_sound.py
執行（Windows）：D:\\miniconda3\\envs\\ann\\python.exe datasets\\extract_mafaulda_sound.py
"""

import re
import sys
from collections import Counter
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
BEARING_FAULT_TYPES = {"underhang", "overhang"}
NO_SEVERITY_FAULT_TYPES = {"normal"}
SEVERITY_PATTERN = re.compile(r"^(?P<value>\d+(?:\.\d+)?)(?P<unit>mm|g)$")
PROGRESS_INTERVAL = 100


def parse_severity(severity: str) -> tuple[float, str]:
    match = SEVERITY_PATTERN.match(severity)
    if match is None:
        raise ValueError(f"無法解析嚴重程度資料夾名稱：{severity!r}")
    return float(match["value"]), match["unit"]


def build_metadata_row(csv_path: Path) -> dict:
    relative_csv = csv_path.relative_to(SOURCE_DIR)
    folders = relative_csv.parts[:-1]
    fault_type = folders[0]

    if fault_type in NO_SEVERITY_FAULT_TYPES:
        expected_depth = 1
    elif fault_type in BEARING_FAULT_TYPES:
        expected_depth = 3
    else:
        expected_depth = 2
    if len(folders) != expected_depth:
        raise ValueError(f"資料夾層數不符合預期（{fault_type} 應為 {expected_depth} 層）：{relative_csv}")

    bearing_fault = folders[1] if expected_depth == 3 else ""
    severity = folders[-1] if expected_depth > 1 else ""
    severity_value, severity_unit = parse_severity(severity) if severity else (np.nan, "")

    return {
        "path": relative_csv.with_suffix(".npy").as_posix(),
        "fault_type": fault_type,
        "bearing_fault": bearing_fault,
        "severity": severity,
        "severity_value": severity_value,
        "severity_unit": severity_unit,
        "filename_hz": float(csv_path.stem),
    }


def read_microphone_signal(csv_path: Path) -> np.ndarray:
    signal = (
        pd.read_csv(csv_path, header=None, usecols=[MICROPHONE_COLUMN])
        .iloc[:, 0]
        .to_numpy(dtype=np.float32)
    )
    if signal.shape != (EXPECTED_SAMPLES,):
        raise ValueError(f"點數不是 {EXPECTED_SAMPLES}（實際 {signal.shape}）：{csv_path}")
    if not np.isfinite(signal).all():
        raise ValueError(f"含有 NaN 或 inf：{csv_path}")
    return signal


def save_npy_atomically(signal: np.ndarray, npy_path: Path) -> None:
    """先寫暫存檔再改名，避免中斷時留下寫到一半的 .npy。"""
    npy_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = npy_path.with_name(npy_path.name + ".tmp")
    with open(temporary_path, "wb") as file:
        np.save(file, signal)
    temporary_path.replace(npy_path)


def count_files_per_folder(root: Path, suffix: str) -> Counter:
    return Counter(path.parent.relative_to(root).as_posix() for path in root.rglob(f"*{suffix}"))


def verify_output(metadata: pd.DataFrame) -> None:
    errors = []

    if len(metadata) != EXPECTED_FILE_COUNT:
        errors.append(f"metadata 列數 {len(metadata)}，預期 {EXPECTED_FILE_COUNT}")

    source_counts = count_files_per_folder(SOURCE_DIR, ".csv")
    output_counts = count_files_per_folder(OUTPUT_DIR, ".npy")
    for folder in sorted(source_counts.keys() | output_counts.keys()):
        if source_counts[folder] != output_counts[folder]:
            errors.append(f"{folder}：原始 {source_counts[folder]} 個，輸出 {output_counts[folder]} 個")

    for relative_path in metadata["path"]:
        signal = np.load(OUTPUT_DIR / relative_path, mmap_mode="r")
        if signal.shape != (EXPECTED_SAMPLES,) or signal.dtype != np.float32:
            errors.append(f"{relative_path}：shape {signal.shape}、dtype {signal.dtype}")

    if errors:
        print("驗證失敗：", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)

    print(f"驗證通過：{len(metadata)} 個檔案，{len(output_counts)} 個資料夾數量與原始一致，"
          f"全部為 {EXPECTED_SAMPLES} 點 float32")


def main() -> None:
    csv_paths = sorted(SOURCE_DIR.rglob("*.csv"))
    if len(csv_paths) != EXPECTED_FILE_COUNT:
        sys.exit(f"原始 CSV 數量 {len(csv_paths)}，預期 {EXPECTED_FILE_COUNT}，停止執行")

    metadata_rows = []
    for index, csv_path in enumerate(csv_paths, start=1):
        row = build_metadata_row(csv_path)
        signal = read_microphone_signal(csv_path)
        save_npy_atomically(signal, OUTPUT_DIR / row["path"])
        row["n_samples"] = signal.size
        metadata_rows.append(row)
        if index % PROGRESS_INTERVAL == 0 or index == len(csv_paths):
            print(f"{index}/{len(csv_paths)}  {row['path']}", flush=True)

    metadata = pd.DataFrame(metadata_rows).sort_values("path", ignore_index=True)
    metadata.to_csv(METADATA_PATH, index=False)
    print(f"已寫入 {METADATA_PATH}")

    verify_output(metadata)


if __name__ == "__main__":
    main()
