# 階段 5：比較模型、挑出候選

## 第一輪的範圍

決定日期：2026-12-04，第一輪。

只做多種模型的基本測試和基本評估，先打通從特徵到交叉驗證成績的流程（[workflow](../workflow.md#工作模式)工作模式第 2 條）。前面階段留給階段 5 的比較，第一輪都不做，見[留給後面階段](#留給後面階段)。

第一輪是實驗，不挑候選：第一版的特徵還沒依錯誤調整過，這時挑出來的模型沒有意義（使用者決定）。

## 怎麼跑

1. 讀 train 的特徵表：1557 個檔，每個檔 31 個特徵和它的類別。
2. 把 1557 個檔分成 5 份。整檔壞掉的 56.1152 不拿來訓練。
3. 每個模型的每一組參數，輪流拿 4 份訓練、1 份打分，打 5 次分取平均。
4. 每個模型留下平均最高的那組參數，記下它的分數和訓練分數，看它把哪些類別猜成哪些。
5. 7 個模型照分數排成一張表。
6. 每個模型用挑出來的那組參數，以全部 train（不含 56.1152）訓練，在 test 上打分，跟訓練分數、交叉驗證的分數放在一起比。

第 6 步是使用者決定的（2026-12-04）：第一輪就看訓練分數、交叉驗證、test 三者的關係。這跟 [workflow](../workflow.md#共通規則) 共通規則第 1 條「test 只在階段 6 的最後量一次」不同。

## 資料

| 項目 | 內容 | 原因 |
|---|---|---|
| 特徵檔 | `datasets/mafaulda-features/train.csv`、`test.csv`（換掉突波），1557、394 檔 | 階段 4 的主要前處理。「不處理突波」那組第一輪不用 |
| 特徵 | `band_01_db` … `band_30_db`、`loudness_db`，31 欄 | [4-data-preparation.md](4-data-preparation.md#程式和檔案) |
| 標籤 | `class`，6 類 | [2-data.md](2-data.md#類別) |

## 分成 5 份

| 決定 | 內容 | 原因 |
|---|---|---|
| 份數 | 5 份，每次 4 份訓練、1 份打分 | 打分的那份約 20%，跟階段 2 切 test 的比例相同 |
| 怎麼切 | 照 42 個最底層資料夾分層（`StratifiedKFold`，用 `folder` 分層），打亂順序，隨機種子 42 | 跟[階段 2 切 test](2-data.md#切-test-set) 的方法一樣，每一份都涵蓋每個資料夾。資料夾分在類別底下，所以各類的比例也跟整份 train 一樣 |
| 整檔壞掉的檔 | 用 `src/preprocessing.py` 的 `exclude_broken_from_training`，從每一輪的 4 份訓練資料裡拿掉 56.1152，打分時照常計分 | [4-data-preparation.md](4-data-preparation.md#決定) |
| 所有模型用同樣的 5 份 | 只切一次，7 個模型調參、打分都用這 5 份 | 分數的差別才會是模型造成的，不是切法造成的 |

## 模型

每個模型前面接 `StandardScaler`（[4-data-preparation.md](4-data-preparation.md#決定-1) 的縮放），放進同一個 `Pipeline`，每一輪只用那 4 份訓練資料算平均和標準差。樹類模型不受縮放影響，一樣接上，讓 7 個模型的流程相同。

| 類型 | 模型 | 參數的候選值 | 組數 | 固定的設定 |
|---|---|---|---|---|
| 基準線 | 全部猜同一類 | — | 1 | 猜訓練資料裡最多的類別（`DummyClassifier(strategy="most_frequent")`） |
| 線性 | logistic regression | C ∈ {0.01, 0.1, 1, 10, 100} | 5 | 最多 5000 輪 |
| 核方法 | SVM（RBF） | C ∈ {0.1, 1, 10, 100, 1000} × gamma ∈ {0.001, 0.01, 0.1, 1} | 20 | — |
| 最近鄰 | k-NN | k ∈ {1, 3, 5, 7, 11, 15, 21} × weights ∈ {uniform, distance} | 14 | — |
| 樹的集成（bagging） | random forest | max_features ∈ {sqrt, 0.5} × min_samples_leaf ∈ {1, 3, 5} | 6 | 500 棵，隨機種子 42 |
| 樹的集成（boosting） | XGBoost | max_depth ∈ {3, 6} × learning_rate ∈ {0.05, 0.1, 0.3} × n_estimators ∈ {200, 500} | 12 | 隨機種子 42 |
| 神經網路 | MLP | 隱藏層 ∈ {(16,), (32,), (64,), (32, 32), (64, 64)} × alpha ∈ {0.0001, 0.001, 0.01} | 15 | 最多 2000 個 epoch，隨機種子 42 |

| 決定 | 原因 |
|---|---|
| 每種類型各試一個 | [workflow 階段 5](../workflow.md#5-比較模型挑出候選) |
| 用 XGBoost | 使用者指定。同樣是梯度提升樹的 HistGradientBoosting 不另外試 |
| MLP 每層不超過 64 個神經元 | 使用者指定 |
| 候選值 | 初始值，沒有依據說它比其他候選值好。C、gamma、alpha、learning_rate 的影響是倍數關係，用等比的間隔 |
| gamma 的候選值 | 標準化後 31 個特徵的變異數都是 1，scikit-learn 預設的 `gamma="scale"` 約 1/31 ≈ 0.03，候選值涵蓋它上下各約 30 倍 |
| 不做類別加權 | normal 在 train 只有 39 檔（2.5%），但 k-NN、MLP 沒有 `class_weight`，只幫部分模型加權，比較就不公平。挑參數用 balanced accuracy，每一類的 recall 也看得到 normal 有沒有被放棄 |
| 隨機種子固定 | 重跑結果相同 |

## 調參

每個模型用 `GridSearchCV`，把候選值的每一組都照[怎麼跑](#怎麼跑)第 3 步跑一次，挑 balanced accuracy 平均最高的一組。

調參和打分用同樣的 5 份，所以挑出來的分數會比實際偏高。模型在沒看過的資料上有多好，由階段 6 量一次 test 回答。

## 評估

用每個模型挑出來的那組參數，同樣的 5 份每一輪都對打分的那份預測（`cross_val_predict`），算[階段 1](1-problem-definition.md#評估指標) 的指標：

| 數字 | 怎麼算 | 用途 |
|---|---|---|
| balanced accuracy | 5 輪各算一次，報平均和標準差 | 比較模型 |
| 訓練分數 | 每一輪在那 4 份訓練資料上算 balanced accuracy，報 5 輪平均 | 跟上一列比，高很多代表模型在背訓練資料 |
| 每一類的 recall、precision | 5 輪的預測合起來算 | 看錯在哪裡；recall 對照 1/6（[階段 1 成功標準](1-problem-definition.md#成功標準和基準線)第 2 條） |
| 混淆矩陣 | 同上 | 同上 |
| 整體準確率 | 同上 | 同上 |

test 上算同樣的數字。test 不做整檔排除，394 檔都計分（[4-data-preparation.md](4-data-preparation.md#決定)）。balanced accuracy 和每一類的 recall 對照[階段 2 的門檻](2-data.md#要比基準線高出多少)，達到門檻才算過。

## 結果

執行日期：2026-12-04，第一輪。依據：[notebooks/5-model-comparison.ipynb](../../notebooks/5-model-comparison.ipynb)。

### 交叉驗證

| 模型 | 挑出來的參數 | 打分的平均 | 標準差 | 訓練分數 |
|---|---|---|---|---|
| SVM（RBF） | C=1000, gamma=0.01 | 0.879 | 0.029 | 1.000 |
| XGBoost | max_depth=3, learning_rate=0.3, n_estimators=500 | 0.859 | 0.024 | 1.000 |
| MLP | 隱藏層 (32, 32), alpha=0.01 | 0.857 | 0.041 | 1.000 |
| random forest | max_features=0.5, min_samples_leaf=1 | 0.832 | 0.010 | 1.000 |
| k-NN | k=1, weights=uniform | 0.762 | 0.017 | 1.000 |
| logistic regression | C=10 | 0.725 | 0.033 | 0.793 |
| 全部猜同一類 | — | 0.167 | 0.000 | 0.167 |

- 前三名只差約 0.02，跟標準差差不多大，分不出高下。
- 除了 logistic regression，訓練分數都是 1.000，把訓練資料背起來了。其中 random forest 和 k=1 的 k-NN 本來就一定全對。logistic regression 連訓練資料都只有 0.793：分界只能是平面，模型太簡單。
- SVM 的 C、XGBoost 的 learning_rate、MLP 的 alpha 挑到候選值裡最大的，k-NN 的 k 挑到最小的。
- 沒有模型出現沒練完的警告。

每一類的 recall（5 輪的預測合起來算）：

| 模型 | normal | horizontal-misalignment | vertical-misalignment | imbalance | underhang | overhang |
|---|---|---|---|---|---|---|
| SVM（RBF） | 0.487 | 0.898 | 0.992 | 0.925 | 0.984 | 0.985 |
| XGBoost | 0.385 | 0.885 | 0.983 | 0.951 | 0.980 | 0.971 |
| MLP | 0.462 | 0.873 | 0.975 | 0.895 | 0.975 | 0.963 |
| random forest | 0.359 | 0.796 | 0.967 | 0.947 | 0.955 | 0.963 |
| k-NN | 0.231 | 0.688 | 0.905 | 0.865 | 0.957 | 0.924 |
| logistic regression | 0.205 | 0.764 | 0.838 | 0.789 | 0.944 | 0.817 |

normal 明顯最低，其他 5 類在前四名模型都有 0.80 以上。

### test

三個分數（這裡的訓練分數是最終模型在全部 train 上的分數）：

| 模型 | 訓練分數 | 交叉驗證 | test |
|---|---|---|---|
| SVM（RBF） | 1.000 | 0.879 | 0.906 |
| random forest | 1.000 | 0.832 | 0.902 |
| MLP | 1.000 | 0.857 | 0.891 |
| XGBoost | 1.000 | 0.859 | 0.887 |
| k-NN | 1.000 | 0.762 | 0.818 |
| logistic regression | 0.779 | 0.725 | 0.731 |
| 全部猜同一類 | 0.167 | 0.167 | 0.167 |

- test 都比交叉驗證高，多數模型高 0.03–0.07，logistic regression 幾乎一樣。可能的原因有兩個，這份資料分不開：最終模型比交叉驗證每一輪多 25% 的訓練資料（normal 從約 31 檔變成 39 檔）；test 很小，normal 只有 10 檔，多猜對 1 檔 balanced accuracy 就高約 0.017。
- test 上前四名只差 0.02，約是 1 檔 normal 的差距，同樣分不出高下。

對照[階段 2 的門檻](2-data.md#要比基準線高出多少)：

| 模型 | balanced accuracy | normal | horizontal-misalignment | vertical-misalignment | imbalance | underhang | overhang |
|---|---|---|---|---|---|---|---|
| SVM（RBF） | 0.906 | 0.6 | 0.925 | 1.000 | 0.910 | 1.000 | 1.000 |
| random forest | 0.902 | 0.6 | 0.850 | 1.000 | 0.970 | 1.000 | 0.990 |
| MLP | 0.891 | 0.6 | 0.925 | 1.000 | 0.851 | 1.000 | 0.971 |
| XGBoost | 0.887 | 0.5 | 0.900 | 0.983 | 0.940 | 1.000 | 1.000 |
| k-NN | 0.818 | 0.5 | 0.800 | 0.917 | 0.776 | 0.947 | 0.971 |
| logistic regression | 0.731 | **0.2（沒過）** | 0.775 | 0.833 | 0.731 | 0.982 | 0.865 |
| 門檻 | 0.211 | 0.5 | 0.300 | 0.267 | 0.254 | 0.239 | 0.240 |

- 除了 logistic regression 的 normal，5 個模型的每一項都過了門檻。
- normal 剛好卡在線上：猜對 6/10 或 5/10，門檻是 5/10，少猜對 1 檔就不過。

### 主要的錯

交叉驗證和 test 看到的一樣，都是跟 imbalance 搞混（格子裡是檔數）：

| 錯誤 | 資料 | SVM | XGBoost | MLP | random forest | k-NN | logistic regression |
|---|---|---|---|---|---|---|---|
| normal 猜成 imbalance | 交叉驗證（共 39 檔） | 15 | 20 | 14 | 23 | 25 | 17 |
| | test（共 10 檔） | 4 | 4 | 3 | 4 | 5 | 6 |
| imbalance 猜成 normal | 交叉驗證（共 266 檔） | 14 | 3 | 10 | 1 | 14 | 6 |
| | test（共 67 檔） | 2 | 0 | 5 | 0 | 8 | 0 |
| horizontal-misalignment 猜成 imbalance | 交叉驗證（共 157 檔） | 10 | 15 | 14 | 24 | 27 | 22 |
| | test（共 40 檔） | 2 | 4 | 1 | 6 | 7 | 7 |

每一類的 precision、整體準確率和完整的混淆矩陣見 notebook 第 5、6 節。

### 結論

第一版的特徵在 test 上，有 5 個模型達到階段 1 的成功標準。但 normal 只猜對 5–6 檔（共 10 檔），剛好卡在門檻上，主要的錯是跟 imbalance 搞混，交叉驗證和 test 一致。

## 留給後面階段

第一輪不做，要不要做還沒決定：

- 挑候選（[workflow 階段 5](../workflow.md#5-比較模型挑出候選)的完成條件之一）。
- normal 和 imbalance 互相猜錯：查猜錯的檔集中在哪些資料夾，例如配重較輕的 `imbalance/6g`、`10g`，回到階段 3 補探索。

- 比較「換掉突波」和「不處理」，並把有突波、沒突波的檔分開看錯誤（[3-eda.md](3-eda.md#錄音有沒有明顯壞掉)、[4-data-preparation.md](4-data-preparation.md#前處理)）。
- 比較頻帶的切法、原始值和 dB、縮放的方法（[4-data-preparation.md](4-data-preparation.md#留給後面階段)）。
- 特徵重要度，以及要不要加特徵選擇（同上）。
- 看錯誤跟轉速有沒有關係，決定要不要把頻帶改成按轉速的倍數切（[3-eda.md](3-eda.md#頻譜)）。
- 類別加權。
- 依錯誤回頭調整特徵、再跑一兩輪（[workflow 階段 5](../workflow.md#5-比較模型挑出候選)）。

## 實作

- `notebooks/5-model-comparison.ipynb` 做完上面全部。模型和候選值寫在 notebook 裡：它們不是 train、test、新資料共用的轉換，不放 `src/`（[文件責任](../workflow.md#文件責任)）。
- 類別轉成 0–5 的整數：XGBoost 只接受整數類別。7 個模型用同一套轉換，順序照 [2-data.md](2-data.md#切-test-set) 各類檔數表：normal、horizontal-misalignment、vertical-misalignment、imbalance、underhang、overhang。
- `GridSearchCV` 不用全部 train 重新訓練（`refit=False`）：全部 train 含 56.1152，而且階段 5 不需要最終模型。
- 環境：ann，scikit-learn 1.9.0、xgboost 3.2.0（2026-12-04 安裝）。
