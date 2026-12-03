"""前處理：把一個檔的錄音處理成可以算特徵的訊號 y。

依據：docs/spec/4-data-preparation.md「前處理」。
三個常數來自 docs/spec/3-eda.md「錄音有沒有明顯壞掉」，交叉驗證每一折都用同樣的數字，不重新決定。
"""

import warnings
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

OUTLIER_THRESHOLD = 2.5  # T：|x_i - 中位數| > T 的點是離群點
SPIKE_MARGIN = 15        # 離群點前後各換掉幾點
BROKEN_FRACTION = 0.10   # 離群點超過全檔點數的這個比例，標記為整檔壞掉


@dataclass(frozen=True)
class Preprocessed:
    signal: np.ndarray            # 處理後的訊號 y（float64）
    outlier_count: int            # 離群點數
    is_broken: bool               # 整檔壞掉：離群點超過全檔點數的 BROKEN_FRACTION
    replaced_count: int           # 換掉的點數；不處理突波、或沒有點可以連線時是 0
    every_point_near_spike: bool  # 每一點前後 SPIKE_MARGIN 點內都有離群點，也就是沒有點可以連線


def spike_neighborhood(is_outlier: np.ndarray, margin: int = SPIKE_MARGIN) -> np.ndarray:
    """回傳每一點要不要換掉：[i - margin, i + margin] 裡有離群點，第 i 點就要換。"""
    outlier_count = np.concatenate([[0], np.cumsum(is_outlier)])
    positions = np.arange(is_outlier.size)
    window_start = np.clip(positions - margin, 0, is_outlier.size)
    window_end = np.clip(positions + margin + 1, 0, is_outlier.size)
    return outlier_count[window_end] - outlier_count[window_start] > 0


def preprocess(signal: np.ndarray, replace_spikes: bool = True) -> Preprocessed:
    """減掉中位數、標出離群點；replace_spikes 為 True 時換掉突波。

    要換的點，用左右最近、不用換的點連成直線取值；只有一邊有點時，用那一邊最近的值補成水平線。
    整個檔都要換時不換，回傳減掉中位數後的訊號，並發出警告。
    """
    signal = np.asarray(signal)
    if signal.ndim != 1 or signal.size == 0:
        raise ValueError(f"訊號要是非空的一維陣列，實際 shape {signal.shape}")

    centered = signal.astype(np.float64)
    centered -= np.median(centered)
    is_outlier = np.abs(centered) > OUTLIER_THRESHOLD
    outlier_count = int(is_outlier.sum())
    to_replace = spike_neighborhood(is_outlier)
    every_point_near_spike = bool(to_replace.all())

    processed = centered
    replaced_count = 0
    if replace_spikes and outlier_count > 0:
        if every_point_near_spike:
            warnings.warn(f"沒有點可以連線：每一點前後 {SPIKE_MARGIN} 點內都有離群點（離群點 {outlier_count} 點），"
                          "不換突波，用減掉中位數後的訊號", stacklevel=2)
        else:
            positions = np.arange(centered.size)
            processed = centered.copy()
            processed[to_replace] = np.interp(positions[to_replace], positions[~to_replace], centered[~to_replace])
            replaced_count = int(to_replace.sum())

    return Preprocessed(
        signal=processed,
        outlier_count=outlier_count,
        is_broken=outlier_count > BROKEN_FRACTION * centered.size,
        replaced_count=replaced_count,
        every_point_near_spike=every_point_near_spike,
    )


def exclude_broken_from_training(
    splits: Iterable[tuple[np.ndarray, np.ndarray]], is_broken: np.ndarray
) -> list[tuple[np.ndarray, np.ndarray]]:
    """交叉驗證時，從每一折的訓練部分拿掉整檔壞掉的檔，驗證部分不動。

    splits：任何一種交叉驗證切法產生的（訓練部分, 驗證部分）索引，例如 StratifiedKFold(...).split(X, y)。
    回傳的 list 可以直接傳給 scikit-learn 的 cv 參數。
    """
    is_broken = np.asarray(is_broken, dtype=bool)
    folds = []
    for train_index, validation_index in splits:
        train_index = np.asarray(train_index)
        folds.append((train_index[~is_broken[train_index]], np.asarray(validation_index)))
    return folds
