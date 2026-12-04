# Machinery-Fault-Classification

用機台運轉的聲音，判斷機台是正常，還是哪一種故障。

資料是 [MAFAULDA](https://www02.smt.ufrj.br/~offshore/mfs/page_01.html) 旋轉機械故障資料集的麥克風錄音，共 1951 筆，分 6 類：normal、horizontal-misalignment、vertical-misalignment、imbalance、underhang、overhang。

做法：每筆錄音算 31 個特徵（30 個頻帶的相對能量，加上音量），比較 7 種模型，用 balanced accuracy 評估。專案照標準 ML 流程分階段進行，流程見 [docs/workflow.md](docs/workflow.md)，每個階段的決定和原因寫在 [docs/spec/](docs/spec/)。

## 目前結果（第一輪）

| 模型 | 交叉驗證 | test |
|---|---|---|
| SVM（RBF） | 0.879 ± 0.029 | 0.906 |
| XGBoost | 0.859 ± 0.024 | 0.887 |
| MLP | 0.857 ± 0.041 | 0.891 |
| random forest | 0.832 ± 0.010 | 0.902 |
| k-NN | 0.762 ± 0.017 | 0.818 |
| logistic regression | 0.725 ± 0.033 | 0.731 |
| 全部猜同一類 | 0.167 ± 0.000 | 0.167 |

數字是 balanced accuracy。normal 只有 49 筆，是最難分的一類。

test 每一類的 recall：

| 模型 | normal | horizontal-misalignment | vertical-misalignment | imbalance | underhang | overhang |
|---|---|---|---|---|---|---|
| SVM（RBF） | 0.600 | 0.925 | 1.000 | 0.910 | 1.000 | 1.000 |
| XGBoost | 0.500 | 0.900 | 0.983 | 0.940 | 1.000 | 1.000 |
| MLP | 0.600 | 0.925 | 1.000 | 0.851 | 1.000 | 0.971 |
| random forest | 0.600 | 0.850 | 1.000 | 0.970 | 1.000 | 0.990 |
| k-NN | 0.500 | 0.800 | 0.917 | 0.776 | 0.947 | 0.971 |
| logistic regression | 0.200 | 0.775 | 0.833 | 0.731 | 0.982 | 0.865 |
| 門檻 | 0.500 | 0.300 | 0.267 | 0.254 | 0.239 | 0.240 |

門檻：每一筆都從 6 類隨機亂猜，能達到這個 recall 的機率不到 5%。test 的 normal 只有 10 筆。

交叉驗證每一類的結果和混淆矩陣見 [docs/spec/5-model-selection.md](docs/spec/5-model-selection.md)。

## 怎麼重現

### 環境

```bash
conda env create -f environment.yml
conda activate machinery-fault-classification
```

notebook 用 VS Code 或 Jupyter 開。

### 不下載資料，只跑模型比較

特徵檔已經在 repo 裡，直接跑 [notebooks/5-model-comparison.ipynb](notebooks/5-model-comparison.ipynb)。

### 從原始資料開始

1. 從 [Kaggle](https://www.kaggle.com/datasets/vuxuancu/mafaulda-full) 下載壓縮檔（12 GB），存成 `datasets/mafaulda-archive/mafaulda.zip`，解壓到 `datasets/`，會得到 `datasets/mafaulda/`。
2. 抽出麥克風訊號、切出 train/test：`python datasets/prepare_mafaulda_sound.py`
3. 算特徵：`python datasets/compute_mafaulda_features.py`
4. 照檔名的編號順序跑 `notebooks/`。

## 資料夾

```
datasets/    資料、資料說明、產生資料的腳本
docs/        流程（workflow.md）、各階段的決定（spec/）、目前的工作（TODO.md）
notebooks/   分析，檔名開頭是階段編號
src/         前處理和算特徵的函式
```

## 授權

程式碼是 [MIT](LICENSE)。MAFAULDA 資料官方沒有標示授權，不在 MIT 範圍內。
