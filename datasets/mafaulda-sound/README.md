# mafaulda-sound（麥克風資料）

MAFAULDA 原始 CSV 的麥克風欄位，**聲音分類用這份**。
軸承資料夾的配重數量、其他感測欄位和規格見[原始資料 README](../mafaulda/README.md)。

## 基本參數

| 項目 | 值 |
|---|---|
| 檔案數 | 1951 個 `.npy`，約 1.9 GB |
| 每檔內容 | 一維陣列，250,000 點，float32 |
| 取樣率 | **51,200 Hz**（資料檔裡沒有存） |
| 每檔長度 | 約 4.883 秒 |
| 轉速 | `metadata.csv` 的 `filename_hz`，通常約 ±0.1 Hz 誤差 |

## 讀取

```python
import numpy as np
import pandas as pd

ROOT = "datasets/mafaulda-sound"
metadata = pd.read_csv(f"{ROOT}/metadata.csv", keep_default_na=False)
signal = np.load(f"{ROOT}/{metadata.loc[0, 'path']}")  # shape (250000,), float32
```

`keep_default_na=False` 讓空欄位維持空字串。
`severity_value` 也會讀成字串，要用數值時需轉型。

## metadata.csv 欄位

| 欄位 | 範例 | 說明 |
|---|---|---|
| `path` | `imbalance/10g/13.9264.npy` | 相對於本資料夾 |
| `fault_type` | `imbalance` | 六大類之一 |
| `bearing_fault` | `cage_fault` | 軸承故障種類，只有 underhang / overhang 有值 |
| `severity` | `10g` | 配重或偏移量的資料夾名，normal 為空。imbalance、underhang、overhang 是配重（g），underhang、overhang 的 0g 代表沒加配重、軸承仍是壞的；兩種不對心是偏移量（mm） |
| `severity_value` | `10.0` | 配重或偏移量的數值，normal 為空 |
| `severity_unit` | `g` | `g`（配重）或 `mm`（偏移量），normal 為空 |
| `filename_hz` | `13.9264` | 轉速（Hz） |
| `n_samples` | `250000` | 點數 |

## 類別與數量

| `fault_type` | `bearing_fault` | 數量 | `severity` |
|---|---|---|---|
| `normal` | | 49 | 無 |
| `horizontal-misalignment` | | 197 | 0.5mm、1.0mm、1.5mm、2.0mm |
| `vertical-misalignment` | | 301 | 0.51mm、0.63mm、1.27mm、1.40mm、1.78mm、1.90mm |
| `imbalance` | | 333 | 6g、10g、15g、20g、25g、30g、35g |
| `underhang` | `cage_fault` | 188 | 0g、6g、20g、35g |
| `underhang` | `outer_race` | 184 | 0g、6g、20g、35g |
| `underhang` | `ball_fault` | 186 | 0g、6g、20g、35g |
| `overhang` | `cage_fault` | 188 | 0g、6g、20g、35g |
| `overhang` | `outer_race` | 188 | 0g、6g、20g、35g |
| `overhang` | `ball_fault` | 137 | 0g、6g、20g、35g |

## 使用時要注意

| 注意事項 | 怎麼做 |
|---|---|
| `bearing_fault` 的名稱不可靠（各來源互相矛盾） | 只當類別代號，**不要解讀成特定零件壞掉** |
| 0g 的軸承故障沒有加配重 | 仍然是故障，**不能當 normal** |
| 同一個 `.npy` 切出的片段很相似 | 必須放在同一個 split |
| 類別不平衡（normal 只有 49 檔） | 切資料和選評估指標時要處理 |
| 模型可能學到轉速而不是故障 | 檢查各類別的轉速分布和模型表現 |
| 134 個軸承故障檔的轉速沒有逐一確認（123 個在 `ball_fault`） | 用到轉速時留意，逐檔清單還沒放進本專案 |
| 另有 2 檔轉速誤差超過 0.2048 Hz | `underhang/outer_race/35g/48.9472`、`vertical-misalignment/1.27mm/24.7808` |

## 重新產生

```bash
# Linux / WSL
/home/salt/.conda/envs/ML/bin/python datasets/extract_mafaulda_sound.py
```

```powershell
# Windows
D:\miniconda3\envs\ann\python.exe datasets\extract_mafaulda_sound.py
```

Linux 約 1 分 20 秒，會覆蓋既有的 `.npy` 和 `metadata.csv`。
[腳本](../extract_mafaulda_sound.py)會自動驗證檔案數量、點數和資料型別。
