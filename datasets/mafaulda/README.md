# MAFAULDA（原始資料）

旋轉機械故障資料集，巴西 UFRJ 的 SMT 實驗室（Signals, Multimedia, and Telecommunications Laboratory）。

查證日期：2026-12-01。內容只根據下面「來源」列的文件，沒有用程式分析資料檔。

## 來源

| 代號 | 文件 |
|---|---|
| 官網 | 官方說明頁 <https://www02.smt.ufrj.br/~offshore/mfs/page_01.html>。本機存檔：`datasets/mafaulda-archive/MAFAULDA __ Machinery Fault Database [Online].html` |
| Kaggle | 本機下載來源 <https://www.kaggle.com/datasets/vuxuancu/mafaulda-full>。頁面的 metadata 存在 `datasets/mafaulda-archive/mafaulda-full-metadata.json` |
| 學士論文 | Matheus A. Marins，*Classificação de falhas em máquinas rotativas utilizando métodos de similaridade e random forest*，UFRJ 學士論文，2016，葡萄牙文。<https://www.smt.ufrj.br/~sergioln/theses/bsc32matheusmarins.pdf>。本機存檔：`datasets/mafaulda-archive/bsc32matheusmarins.pdf` |
| 期刊 | M. A. Marins、F. M. L. Ribeiro、S. L. Netto、E. A. B. da Silva，*Improved similarity-based modeling for the classification of rotating-machine failures*，Journal of the Franklin Institute 355 (2018) 1913–1930。<https://www.smt.ufrj.br/~sergioln/papers/IJ28.pdf>。本機存檔：`datasets/mafaulda-archive/IJ28.pdf` |

官網列的聯絡人 Felipe M. L. Ribeiro 是學士論文的指導老師之一、期刊的共同作者。三份文件出自同一個團隊，說法一致不算獨立佐證。

### Kaggle 版本

| 項目 | 內容 |
|---|---|
| 名稱 | MaFaulDa Full，版本 1 |
| 上傳者 | Vũ Xuân Cừ，不在官網和兩篇論文的作者裡 |
| 日期 | 修改 2022-05-25，發布 2022-06-21 |
| 說明文字 | 空白 |
| 壓縮檔 | `archive.zip`，標示 12.254 GB，列出 1951 個 CSV，都在 `mafaulda/` 底下 |

本機：壓縮檔存在 `datasets/mafaulda-archive/mafaulda.zip`（13,157,899,016 bytes，即 12.254 GiB，跟 Kaggle 標示的大小相同），解壓縮到本資料夾。

### 授權

- 官網說明頁沒有授權、使用條款或引用要求，只有一行聯絡方式（felipe.ribeiro@smt.ufrj.br）。只看了這一頁。
- Kaggle 的授權欄是 `Unknown`。
- 沒有標示授權，不等於可以自由使用或散布。

## 實驗設定

出處：官網 1.1、1.2、1.4 節。

- 機台：SpectraQuest 的 Machinery Fault Simulator（MFS）Alignment-Balance-Vibration Trainer（ABVT），實驗室用的旋轉機械模擬台。
- 狀態都是人工製造的（官網原文 simulated states）。

| 機台規格 | 值 |
|---|---|
| 馬達 | 1/4 CV，直流 |
| 轉速範圍 | 700–3600 rpm |
| 系統重量 | 22 kg |
| 轉軸直徑 | 16 mm |
| 轉軸長度 | 520 mm |
| 轉子 | 15.24 cm |
| 兩顆軸承的距離 | 390 mm |

各狀態怎麼製造：

| 狀態 | 做法 |
|---|---|
| 正常 | 沒有故障，每筆固定一個轉速，737–3686 rpm，間隔約 60 rpm |
| 不平衡 | 轉子上加 6–35 g 的配重。30 g 以下的轉速跟正常相同；30 g 以上振動太大，轉速到不了 3300 rpm 以上 |
| 水平不對心 | 馬達轉軸水平位移 0.5、1.0、1.5、2.0 mm，轉速範圍跟正常相同 |
| 垂直不對心 | 馬達轉軸垂直位移 0.51、0.63、1.27、1.40、1.78、1.90 mm，轉速範圍跟正常相同 |
| 軸承故障 | 機台廠商提供 3 顆有缺陷的軸承，每顆壞的零件不同。一次裝一顆，裝在兩個位置之一：underhang 在轉子和馬達之間，overhang 在外側（轉子在軸承和馬達之間）。沒有不平衡時軸承故障幾乎測不出來，所以另外加配重 |

## 檔案和欄位

出處：官網 1.4、2 節。

- 每筆量測是一個 CSV 檔，8 欄，每欄一個感測器。
- 每筆量測：官網寫 50 kHz 取樣、5 秒、250,000 點（取樣率的矛盾見[已知缺陷](#已知缺陷)）。

| 第幾欄 | 感測器 |
|---|---|
| 1 | 轉速計，可用來估計轉速 |
| 2–4 | underhang 軸承的加速度計：軸向（axial）、徑向（radial）、切向（tangential） |
| 5–7 | overhang 軸承的加速度計：軸向、徑向、切向 |
| 8 | 麥克風 |

## 類別

出處：數量來自官網 1.4 節，資料夾名稱來自 Kaggle metadata 的檔案路徑。本機實際的檔數還沒有對過。

```
mafaulda/                          官網數量
├── normal/                          49
├── horizontal-misalignment/        197   水平位移
│   └── 0.5mm/ 1.0mm/ 1.5mm/ 2.0mm/
├── vertical-misalignment/          301   垂直位移
│   └── 0.51mm/ 0.63mm/ 1.27mm/ 1.40mm/ 1.78mm/ 1.90mm/
├── imbalance/                      333   轉子上的配重
│   └── 6g/ 10g/ 15g/ 20g/ 25g/ 30g/ 35g/
├── underhang/                      558   缺陷軸承在轉子和馬達之間
│   └── cage_fault/ outer_race/ ball_fault/
│       └── 0g/ 6g/ 20g/ 35g/
└── overhang/                       513   缺陷軸承在外側
    └── cage_fault/ outer_race/ ball_fault/
        └── 0g/ 6g/ 20g/ 35g/
                                   1951
```

每個最底層資料夾的官網數量：

| 水平位移 | 0.5mm | 1.0mm | 1.5mm | 2.0mm |
|---|---|---|---|---|
| 筆數 | 50 | 49 | 49 | 49 |

| 垂直位移 | 0.51mm | 0.63mm | 1.27mm | 1.40mm | 1.78mm | 1.90mm |
|---|---|---|---|---|---|---|
| 筆數 | 51 | 50 | 50 | 50 | 50 | 50 |

| 不平衡配重 | 6g | 10g | 15g | 20g | 25g | 30g | 35g |
|---|---|---|---|---|---|---|---|
| 筆數 | 49 | 48 | 48 | 49 | 47 | 47 | 45 |

軸承故障。官網的總表和 1.4.5 節的分表用了不同的名稱，下表照頁面上的順序和合計對應，名稱的矛盾見[已知缺陷](#已知缺陷)：

| 資料夾 | 官網總表的名稱 | 官網分表的名稱 | 0g | 6g | 20g | 35g | 合計 |
|---|---|---|---|---|---|---|---|
| `underhang/cage_fault` | Cage fault | outer track | 49 | 48 | 49 | 42 | 188 |
| `underhang/outer_race` | Outer race | rolling elements | 49 | 49 | 49 | 37 | 184 |
| `underhang/ball_fault` | Ball fault | inner track | 50 | 49 | 49 | 38 | 186 |
| `overhang/cage_fault` | Cage fault | outer track | 49 | 49 | 49 | 41 | 188 |
| `overhang/outer_race` | Outer race | rolling elements | 49 | 49 | 49 | 41 | 188 |
| `overhang/ball_fault` | Ball fault | inner track | 49 | 43 | 25 | 20 | 137 |

0g 是沒有加配重，軸承仍然是壞的（學士論文 2.3 節：除了平衡的配置，另外加了 3 種不平衡）。

## 規格

出處：官網 1.2、1.3 節。

軸承：

| 項目 | 值 |
|---|---|
| 滾珠數 | 8 |
| 滾珠直徑 | 0.7145 cm |
| 保持架直徑 | 2.8519 cm |

軸承特徵頻率，單位 CPM/rpm，也就是轉軸每轉一圈出現幾次：

| 保持架（FTF） | 外環（BPFO） | 內環（BPFI） | 滾珠自轉（BSF） |
|---|---|---|---|
| 0.3750 | 2.9980 | 5.0020 | 1.8710 |

感測器：

| 感測器 | 型號 | 規格 |
|---|---|---|
| 單軸加速度計 × 3（徑向、軸向、切向） | IMI 601A01 | 100 mV/g（±20%），0.27–10,000 Hz（±3 dB），±50 g |
| 三軸加速度計 × 1 | IMI 604B31 | 100 mV/g（±20%），0.5–5,000 Hz（±3 dB），±50 g |
| 轉速計 | Monarch Instrument MT-190（類比） | |
| 麥克風 | Shure SM81 | 20–20,000 Hz |
| 擷取卡 × 2（每片 4 通道） | National Instruments NI 9234 | 取樣率 51.2 kHz |

## 已知缺陷

文件之間互相矛盾、或沒寫清楚的地方。

### 軸承故障的名稱互相矛盾

| 資料夾（= 官網總表的名稱） | 官網 1.4.5 節分表 | 學士論文表 2.2 |
|---|---|---|
| `cage_fault`（保持架） | outer track（外環） | Defeito A：gaiola（保持架） |
| `outer_race`（外環） | rolling elements（滾動體） | Defeito B：elemento rolante（滾動體） |
| `ball_fault`（滾珠） | inner track（內環） | Defeito C：parte externa（外側部分） |

- 對應方式：比對各表每種配重的筆數。underhang 三組的筆數都不同，可以唯一對應；overhang 的 `cage_fault` 和 `outer_race` 每種配重的筆數完全相同（49 / 49 / 49 / 41），只能照頁面上的順序對應。
- 期刊用 outer track、rolling elements、inner track 三個名稱，沒有筆數表，無法對應到資料夾。
- 所以資料夾名稱不能用來判斷實際是哪個零件壞掉。

### 學士論文表 2.2 的 underhang、overhang 標反

- 學士論文 2.2.3 節：非倒置軸承（não invertido）在轉子和馬達之間，也就是 underhang；倒置軸承（invertido）是外側，也就是 overhang。
- 2.3 節內文：倒置 513 筆、非倒置 558 筆，跟官網一致。
- 表 2.2 的區塊標籤相反：標「非倒置」的區塊合計 513，標「倒置」的區塊合計 558。

### 取樣率

- 官網 1.4 節、期刊 4.1 節、學士論文 2.3 節：50 kHz、5 秒、250,000 點。
- 官網 1.3 節：擷取卡 NI 9234 的取樣率是 51.2 kHz。用 51.2 kHz 算，250,000 點是約 4.883 秒。
- 哪個才是資料實際的取樣率，文件無法確定。

### 檔名沒有說明

- 檔名是 `12.288.csv` 這類數字（Kaggle metadata 的路徑）。
- 官網、學士論文、期刊都沒寫檔名代表什麼；Kaggle 的說明文字是空白。

### CSV 有沒有表頭沒寫

- 官網沒寫 CSV 有沒有表頭。
- Kaggle metadata 的欄位名稱是 `4.5595`、`0.1752` 這類數字。

### 轉速的敘述

- 官網規格表的轉速範圍是 700–3600 rpm；正常的轉速卻寫到 3686 rpm（官網 1.4.1 節、期刊、學士論文）。
- 不平衡 30 g 以下：官網和期刊寫轉速跟正常的 49 個值相同，但官網表格 10g、15g 各 48 筆，25g 47 筆。
- 不平衡 30 g 以上：期刊寫只有 44 個轉速，但官網表格 30g 47 筆、35g 45 筆。

### 軸承故障加的配重

- 官網 1.4.5 節文字：6、20、35 g。
- 期刊、學士論文的文字：6、10、20 g。
- 官網分表、學士論文表 2.2、資料夾名稱：0、6、20、35 g。

### 垂直不對心的筆誤

- 官網 1.4.4 節文字寫「shifting the motor shaft horizontally」，並列出 17.8 mm；同一節表格是 1.78 mm。期刊寫 vertically、1.78 mm。
- 學士論文 2.3 節把垂直不對心那段的標題也寫成「Desalinhamento Horizontal」（水平不對心）。

### 官網簡介的「inner and outer bearing faults」

- 官網 1.1 節列 6 種狀態，最後兩種寫「inner and outer bearing faults」。
- 對照官網 1.4 節總表的 6 類，這兩種是 underhang bearing、overhang bearing，也就是軸承裝的位置；學士論文也用「內側／外側軸承」（mancal interno／externo）稱呼這兩個位置。
- 這個寫法容易誤讀成內環、外環故障。

### 加速度計型號的位置沒寫

- 官網列了 3 顆單軸 IMI 601A01 和 1 顆三軸 IMI 604B31；欄位說明是 underhang、overhang 各三個方向。
- 哪一組是哪個型號，官網、期刊、學士論文都沒寫。

### Kaggle 版和官網版是否相同，沒有比對

- Kaggle 的上傳者不在作者裡，說明文字空白，看不出是否改過檔案。
- 官網提供 `full.zip`（標示 13.0 GB），本機下載的是 Kaggle 版。
