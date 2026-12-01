# 階段 2：取得資料

## 找資料集

查證日期：2026-11-26。

### 條件

從[階段 1](1-problem-definition.md) 推出來：

| 條件 | 來自階段 1 的哪裡 |
|---|---|
| 錄的是機台的聲音 | 需求：根據聲音分類 |
| 有正常，也有不同種類的異常 | 輸入和輸出：正常一類，加上每一種異常各一類 |
| 每筆錄音都標好類別 | 問題類型：監督式學習 |

### 選定：MAFAULDA

- 官方頁面：<https://www02.smt.ufrj.br/~offshore/mfs/page_01.html>
- 下載來源：Kaggle <https://www.kaggle.com/datasets/vuxuancu/mafaulda-full>，第三方上傳。

| 項目 | 官方說明 |
|---|---|
| 對象 | 實驗室的旋轉機台 |
| 類別 | 正常，加上 5 種異常：水平不對心、垂直不對心、不平衡、underhang 軸承故障、overhang 軸承故障 |
| 聲音 | 有麥克風 |
| 錄音檔數 | 1951 |
| 取樣率 | 50 kHz |
| 授權 | 官方頁面和 Kaggle 都沒有標示 |

**原因**：三個條件都符合；在符合條件的候選裡錄音檔數最多。備案 UOEMD 每類只有 16 檔。

**注意**：

- 授權沒有標示，不代表可以自由使用或散布。能不能用在本專案，未確認。
- 實驗室錄的，不是工廠現場錄音。查到的候選都是實驗室或模擬環境錄的，不過搜尋範圍有限。

### 備案：UOEMD-VAFCVS

University of Ottawa Electric Motor Dataset，定速與變速。
<https://data.mendeley.com/datasets/msxs4vj48g/2>｜DOI：<https://doi.org/10.17632/msxs4vj48g.2>

| 項目 | 說明所寫 |
|---|---|
| 對象 | 8 台 3 相電動機，故障是人工製造的 |
| 類別 | 健康，加上 7 種異常：轉子彎曲、軸承故障、轉子斷條、轉子不對心、轉子不平衡、定子繞組、電壓不平衡 |
| 聲音 | 有麥克風，在 CSV 的第 2 欄 |
| 錄音檔數 | 128（8 類 × 8 種轉速 × 2 種負載），每類 16 檔，每檔 10 秒 |
| 取樣率 | 42 kHz（未驗證） |
| 授權 | CC BY 4.0 |

- 有升速、降速的檔案，錄音中轉速會變。
- 缺點：每類只有 16 檔。
- 什麼時候啟用：MAFAULDA 走不通時。啟用時，階段 2 的下載、資料說明、檢查都要對它重做一次。

## 檢查資料本身

### 基本檢查

檢查日期：2026-12-01。對象：`datasets/mafaulda/` 的原始 CSV。依據：[notebooks/2-basic-checks.ipynb](../../notebooks/2-basic-checks.ipynb)。

| 檢查 | 對照的說法 | 結果 | 一致 | notebook |
|---|---|---|---|---|
| 檔案清單 | Kaggle metadata 列出 1951 個 CSV | 本機 1951 個檔案，全部是 CSV，路徑跟 Kaggle 列的完全相同 | 是 | 1 節 |
| 各資料夾的檔數 | 官網：42 個資料夾，共 1951 筆 | 42 個資料夾，每個的檔數都跟官網相同 | 是 | 2 節 |
| 表頭 | 官網沒寫 | 1951 個檔案的第一行都是數字，沒有表頭 | — | 3 節 |
| 欄數 | 官網：8 欄 | 1951 個檔案都是 8 欄 | 是 | 3 節 |
| 列數 | 官網：每筆 250,000 點 | 1951 個檔案都是 250,000 列 | 是 | 3 節 |
| 型別 | 官網沒寫 | 每一欄都是浮點數（float64），沒有文字 | — | 3 節 |
| 缺值 | 官網沒寫 | 沒有空格或 NaN，也沒有無限大 | — | 3 節 |

結論：基本檢查沒有發現問題。本機資料跟 Kaggle 列的檔案相同，結構跟官網的說法一致。

### 缺陷處理

決定日期：2026-12-01。每一列對應 [datasets/mafaulda/README.md](../../datasets/mafaulda/README.md#已知缺陷)「已知缺陷」裡的一項。判斷標準：會不會影響後面怎麼用這份資料（聲音怎麼讀、類別怎麼分、test set 怎麼切）。

| 缺陷 | 怎麼處理 | 結果和決定 | 依據 |
|---|---|---|---|
| 軸承故障的名稱互相矛盾 | 不處理 | 各來源的說法都不同，無法確定哪個對。`cage_fault`、`outer_race`、`ball_fault` 只當沒有意義的代號，不拿來當類別 | — |
| 學士論文表 2.2 的 underhang、overhang 標反 | 不處理 | 只有論文表格寫錯；官網、學士論文內文、資料夾名稱三者一致 | — |
| 取樣率 | 用 notebook 查 | **51,200 Hz**，每檔 250,000 點約 4.883 秒。用電網 60 Hz 雜訊當時鐘：51,200 的預期位置上有 5 個倍頻存在（60、120、180、240、360 Hz，在 88–97% 的檔案出現），50,000 的預期位置 0 個（11–26%）。官網 1.3 節擷取卡寫的 51.2 kHz 正確，官網 1.4 節和兩篇論文寫的 50 kHz 不採用。限制：這個結論的前提是「位置固定的那串峰是 60 Hz 電網雜訊」 | [notebooks/2-defect-checks.ipynb](../../notebooks/2-defect-checks.ipynb) 第 2 節 |
| 檔名沒有說明 | 用 notebook 查 | **檔名是轉速，單位 Hz**。1951 個檔名都是 0.2048 Hz（51,200 ÷ 250,000）的整數倍。用轉速計脈衝量得到轉速的 1817 檔中，1815 檔跟檔名相差在 0.2048 Hz 以內（99.89%），相差的中位數 0.05 Hz。不吻合 2 檔：`underhang/outer_race/35g/48.9472`（差 0.332 Hz）、`vertical-misalignment/1.27mm/24.7808`（差 0.228 Hz），先不處理。另有 134 檔的轉速計多了窄脈衝，量不到轉速，檔名未驗證，其中 123 檔在 `ball_fault` 底下，完整清單在 notebook | [notebooks/2-defect-checks.ipynb](../../notebooks/2-defect-checks.ipynb) 第 3 節 |
| CSV 有沒有表頭沒寫 | 已有答案 | 沒有表頭 | [基本檢查](#基本檢查) |
| 轉速的敘述 | 併進檔名的檢查 | 檔名已確認是轉速，之後用每個檔案的檔名當轉速，文件對轉速的描述不再處理。量不到轉速的 134 檔，檔名當轉速是推定 | [notebooks/2-defect-checks.ipynb](../../notebooks/2-defect-checks.ipynb) 第 3 節 |
| 軸承故障加的配重 | 不處理，採用資料夾名稱 | 配重是 0、6、20、35 g，跟官網分表、學士論文表 2.2 一致。0g 是沒加配重（學士論文 2.3 節：除了平衡的配置，另外加 3 種不平衡），軸承仍然是壞的 | — |
| 垂直不對心的筆誤 | 不處理 | 資料夾名稱 `1.78mm` 跟官網表格一致，只是內文打錯 | — |
| 官網簡介的「inner and outer bearing faults」 | 不處理 | 只是措辭，資料夾名稱是 underhang、overhang，不會讀錯 | — |
| 加速度計型號的位置沒寫 | 不處理 | [階段 1](1-problem-definition.md) 的需求是根據聲音分類，只用麥克風（第 8 欄），用不到加速度計 | — |
| Kaggle 版和官網版是否相同 | 用 notebook 查 | **相同**。官網 `full.zip`（伺服器標示 2017-04-08）和本機 Kaggle 版 zip 的 1951 個 CSV，路徑、大小、CRC32 全部相同；本機解壓縮出來的 CSV 也全部跟 zip 相同。官網 zip 的檔案目錄存在 `datasets/mafaulda-archive/official-full-zip-directory.json` | [notebooks/2-defect-checks.ipynb](../../notebooks/2-defect-checks.ipynb) 第 1 節 |

## 處理階段 1 留下的項目

### 類別

決定日期：2026-12-02。[階段 1](1-problem-definition.md) 留下「具體分成哪幾類」，要有資料才能定。

**分成 6 類，用最上層的資料夾**：

| 類別 | 檔數 | 底下的資料夾 |
|---|---|---|
| normal | 49 | — |
| horizontal-misalignment | 197 | 4 種偏移量 |
| vertical-misalignment | 301 | 6 種偏移量 |
| imbalance | 333 | 7 種配重 |
| underhang | 558 | 3 種軸承代號 × 4 種配重 |
| overhang | 513 | 3 種軸承代號 × 4 種配重 |

檔數來自[基本檢查](#基本檢查)，跟官網相同。

**原因**：

- 階段 1 的假設是正常一類，加上每一種異常各一類。官網 1.1 節列的 6 種狀態，跟最上層的 6 個資料夾一一對應。
- 軸承代號（`cage_fault`、`outer_race`、`ball_fault`）不當類別，見[缺陷處理](#缺陷處理)。
- 偏移量和配重是同一種異常的不同程度，不當類別。
- 不把 underhang、overhang 合成一類「軸承故障」：缺陷軸承裝在哪個位置是官網定義的兩種狀態，知道是哪一顆軸承壞了對維修也比較有用。

**帶出的事**：

- 類別數 $K = 6$，基準線（全部猜同一類）的 balanced accuracy 是 $1/6$。
- 0g 的軸承故障歸在 underhang、overhang，不算 normal，因為軸承仍然是壞的。
- underhang、overhang 的檔案大多也加了不平衡的配重（6、20、35 g），要分辨的是軸承有沒有壞，不是有沒有不平衡。
- 各類的檔數最多差約 11 倍（normal 49、underhang 558），切 test set 時要考慮。

### 要比基準線高出多少

決定日期：2026-12-02。[階段 1](1-problem-definition.md) 留下「要比基準線高出多少才算數」：test 的筆數有限，隨機亂猜也可能靠運氣超過 $1/K$。

**門檻**：每一筆都從 6 類裡隨機亂猜，能達到這個分數的機率不到 5%。階段 6 量 test 時，下面每一項都要達到門檻。階段 1 成功標準的「高於 $1/K$」，具體就是要高到這裡的門檻。

| 項目 | test 筆數 | 門檻 |
|---|---|---|
| balanced accuracy | 394 | 0.2114 |
| recall：normal | 10 | 5 / 10 = 0.500 |
| recall：horizontal-misalignment | 40 | 12 / 40 = 0.300 |
| recall：vertical-misalignment | 60 | 16 / 60 = 0.267 |
| recall：imbalance | 67 | 17 / 67 = 0.254 |
| recall：underhang | 113 | 27 / 113 = 0.239 |
| recall：overhang | 104 | 25 / 104 = 0.240 |

test 筆數來自[切 test set](#切-test-set)。依據：[notebooks/2-baseline-margin.ipynb](../../notebooks/2-baseline-margin.ipynb)。

**算法**：

- 每一類的 recall：要算 $P(X_k \ge x)$，也就是亂猜時第 $k$ 類（test 有 $n_k$ 筆）猜中 $x$ 筆以上的機率。門檻是使 $P(X_k \ge x) < 5\%$ 的最小 $x$，recall 門檻是 $x / n_k$。$X_k$ 服從二項分布 $\text{Bin}(n_k, 1/6)$，機率可以直接算。
- balanced accuracy：要算 $P(\text{BA} \ge b)$，也就是亂猜時 balanced accuracy 達到 $b$ 以上的機率。門檻是使 $P(\text{BA} \ge b) < 5\%$ 的最小 $b$。這個機率沒有現成的公式，改用模擬：亂猜 1,000,000 次，取 $\text{BA} \ge b$ 的比例。模擬的平均和標準差跟理論值相差不到 0.0001。

**原因**：

- 參考對象沿用階段 1 定 $1/K$ 時的「每一筆都隨機亂猜」。5% 是常用的顯著水準。
- 門檻只由各類在 test 的筆數決定，跟切的隨機種子無關，所以在切之前就定好，不會看了 test 才訂。
- 需求沒有給目標數字，這仍然是「有沒有學到東西、有沒有放棄任何一類」的最低標準。

## 切 test set

決定日期：2026-12-02。

| 項目 | 決定 |
|---|---|
| 單位 | 檔案，一個 CSV 是一次錄音 |
| 分層 | 42 個最底層資料夾，每個各自隨機抽 round(20% × 檔數) 個檔案當 test |
| 比例 | 20% |
| 隨機種子 | 42 |

各類的檔數：

| 類別 | 全部 | test | train |
|---|---|---|---|
| normal | 49 | 10 | 39 |
| horizontal-misalignment | 197 | 40 | 157 |
| vertical-misalignment | 301 | 60 | 241 |
| imbalance | 333 | 67 | 266 |
| underhang | 558 | 113 | 445 |
| overhang | 513 | 104 | 409 |
| 合計 | 1951 | 394 | 1557 |

依據：[notebooks/2-baseline-margin.ipynb](../../notebooks/2-baseline-margin.ipynb) 第 1 節。

**原因**：

- 單位用檔案：後面的階段可能把一段錄音切成好幾段，同一段錄音切出的片段要在同一邊。
- 不把整個資料夾留給 test：normal 只有一個資料夾，整個放進 test 就沒有 normal 可以訓練，放進 train 就沒有 normal 可以測。
- 分到最底層資料夾：各類的檔數最多差約 11 倍，整份資料一起隨機抽，normal 在 test 有幾檔會隨種子變動。分到最底層資料夾，test 涵蓋每種程度、每個軸承代號，比例跟整份資料一樣。
- 比例 20%：比例越高，test 的成績越細，但 normal 只有 49 檔，test 拿走越多，能訓練的越少。
- 只用資料夾和檔數，沒有看資料內容。

**假設**：test 的每個檔案，train 都有同一個資料夾、只差轉速的檔案。所以 test 的成績代表「同一台機台、看過的故障程度、新錄的一段」，不代表沒看過的故障程度，也不代表別台機台。

**清單**：`datasets/mafaulda-sound/metadata.csv` 的 `split` 欄，由 [datasets/prepare_mafaulda_sound.py](../../datasets/prepare_mafaulda_sound.py) 產生。腳本重跑時，新切的結果跟這份清單不同就會停止，不寫任何檔案。

**驗證**（2026-12-02 執行腳本）：

| 判定標準 | 結果 |
|---|---|
| 每個最底層資料夾的 test 檔數 = round(20% × 檔數) | 42 個資料夾都符合 |
| test 394、train 1557，兩邊不重疊，合起來是全部 1951 個原始檔案 | 符合 |
| 同一個種子重跑，test 清單相同 | 同一次執行切兩次相同；另開一次執行切的結果，跟 `metadata.csv` 也相同 |

train、test 的轉速範圍都是約 12–62 Hz，中位數分別是 35.64、37.07 Hz。

## 轉成好讀的格式

決定日期：2026-12-02。跟[切 test set](#切-test-set) 用同一支腳本：[datasets/prepare_mafaulda_sound.py](../../datasets/prepare_mafaulda_sound.py)。

輸出在 `datasets/mafaulda-sound/`：

| 項目 | 內容 |
|---|---|
| 訊號 | 只留麥克風（原始 CSV 第 8 欄）。每個原始檔案存成一個 `.npy`，250,000 點，float32 |
| 資料夾 | `train/`、`test/` 底下，各自照原始資料的資料夾結構 |
| 取樣率 | 51,200 Hz（[缺陷處理](#缺陷處理)），`.npy` 裡沒有存 |
| `metadata.csv` | 每個檔案一列：`path`（相對於 `datasets/mafaulda-sound/`）、`split`、`class`、`folder`（最底層資料夾）、`speed_hz`（取自檔名，見[缺陷處理](#缺陷處理)） |

`.npy` 約 1.9 GB，不進版控，用腳本重新產生，約 3 分鐘；`metadata.csv` 進版控。

**原因**：

- 只留麥克風：[階段 1](1-problem-definition.md) 的需求是根據聲音分類。
- 分成 `train/`、`test/` 兩個資料夾：後面的階段只讀 `train/`，不會不小心用到 test。
- float32：大小是 float64 的一半，轉換造成的誤差在 float32 的捨入精度以內（見下表）。

**驗證**（2026-12-02 執行腳本）：

| 判定標準 | 結果 |
|---|---|
| 1951 個 `.npy`，跟 `metadata.csv` 一一對應，每個 250,000 點、float32 | 符合 |
| 沒有 NaN 或 inf | 符合 |
| 轉成 float32 前後的相對誤差 $\le 2^{-24} \approx 5.96 \times 10^{-8}$ | 符合，最大 $5.94 \times 10^{-8}$ |
