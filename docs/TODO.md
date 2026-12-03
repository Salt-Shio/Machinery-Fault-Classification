# TODO

目前階段：[階段 4：準備資料](workflow.md#4-準備資料)，第一輪。規格討論中，定案後在這裡列出工作。

## 回到階段 3：音量只算 20 Hz–20 kHz、頻帶能量改用加總（討論階段 4 特徵時，發現音量主要量到 22–23 kHz 的峰而加）

結果和決定改進 `docs/spec/3-eda.md`。

- [x] `notebooks/3-loudness.ipynb`：補範圍外的能量占比；音量改成只算 20 Hz–20 kHz，按類別、按轉速重跑，用原本的兩條標準重新判斷
- [x] `notebooks/3-spectrum.ipynb`：頻帶能量從平均改成加總，重跑「轉速會不會改變頻譜的形狀」
- [x] `notebooks/3-waveforms.ipynb`：用 15 kHz 以下的訊號重新量突波前後換幾點（重跑音量後，有突波的檔在 20 Hz–20 kHz 仍比較大聲而加）
- [x] `notebooks/3-waveforms.ipynb`：補「換掉突波後，有突波的檔還比較大聲嗎」，跟同資料夾、轉速相近的檔比（同上）
- [x] `notebooks/3-waveforms.ipynb`：補第 6 節，`underhang/cage_fault/35g/51.8144` 的頻譜和播放；第一輪只記錄，不決定要不要排除（重跑音量後發現它 20 Hz–20 kHz 特別小聲而加）
- [x] `docs/spec/3-eda.md`：音量、頻譜、錄音有沒有明顯壞掉三節寫方法修改紀錄，更新數字和決定；22–23 kHz 的峰、20 Hz 以下能量特別多的 2 檔列入留給後面階段
- [x] `docs/spec/4-data-preparation.md`：前處理驗證裡對照 `3-loudness.ipynb` 音量的那一條，改成對照全頻段標準差；51.8144 若排除，整檔排除那一條跟著改
