# TODO

目前階段：[階段 2：取得資料](workflow.md#2-取得資料)。已完成找資料集、下載、看文件寫資料說明，以下是剩下的工作。

## 1. 基本檢查（notebook）

跟官網和 `datasets/mafaulda/README.md` 對照。notebook：`notebooks/2-basic-checks.ipynb`，結果寫進 `docs/spec/2-data.md`。

- [x] 各資料夾的檔數
- [x] 每個檔案的欄數、列數
- [x] 型別
- [x] 缺值
- [x] 有沒有表頭

## 2. 缺陷處理與佐證（notebook）

notebook：`notebooks/2-defect-checks.ipynb`，結果和決定寫進 `docs/spec/2-data.md` 的缺陷處理表。

- [x] 決定 README「已知缺陷」裡哪些要查、哪些直接接受，附理由
- [x] 用 notebook 查要查的缺陷（取樣率、檔名、Kaggle 版和官網版比對），寫下結果和因此做的決定

## 3. 處理階段 1 留下的項目

- [x] 定具體分成哪幾類，寫進 `docs/spec/2-data.md`

## 4. 決定 test set 的切法

寫進 `docs/spec/2-data.md`。門檻的計算：`notebooks/2-baseline-margin.ipynb`。

- [x] 切法
- [x] 要比基準線高出多少才算數（階段 1 留下的項目）

## 5. 提取聲音、正式切 test set（script）

- [x] 從原始 CSV 提取麥克風訊號
- [x] 照第 4 項的切法切出 test set
