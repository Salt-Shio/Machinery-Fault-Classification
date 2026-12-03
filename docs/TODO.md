# TODO

目前階段：[階段 4：準備資料](workflow.md#4-準備資料)，第一輪。

## 實作前處理和特徵

規格：`docs/spec/4-data-preparation.md` 的前處理、特徵、實作三節。驗證結果寫進同一份 spec 的驗證表。

- [x] `src/preprocessing.py`：減掉中位數、標出離群點、換掉突波（可以關掉）、標記整檔壞掉；交叉驗證時從每一折的訓練部分拿掉整檔壞掉的檔
- [x] `src/features.py`：頻譜、30 個相對頻帶能量（dB）、音量（dB），含能量下限
- [x] `datasets/compute_mafaulda_features.py`：產生 `datasets/mafaulda-features/` 的 4 個 CSV
- [x] `notebooks/4-preparation-checks.ipynb`：照 spec 實作一節的驗證判定標準檢查
- [x] `docs/spec/4-data-preparation.md`：前處理、實作兩節的驗證表補上結果
