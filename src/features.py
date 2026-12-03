"""特徵：從前處理後的訊號算出 31 個特徵，30 個相對頻帶能量（dB）加上音量（dB）。

依據：docs/spec/4-data-preparation.md「特徵」。
"""

import warnings

import numpy as np
from scipy.signal import welch

SAMPLE_RATE = 51_200      # docs/spec/2-data.md 缺陷處理
SEGMENT_SAMPLES = 51_200  # Welch 法每段 1 秒，docs/spec/3-eda.md 頻譜
OVERLAP_SAMPLES = 25_600  # 每次往後挪半段
RANGE_LOW, RANGE_HIGH = 20, 20_000  # Hz，docs/spec/3-eda.md 頻譜：麥克風 Shure SM81 的規格
N_BANDS = 30
BAND_EDGES = RANGE_LOW * 10.0 ** (np.arange(N_BANDS + 1) / 10)  # 20 × 10^(k/10)，k = 0…30，對數等寬
ENERGY_FLOOR = 1e-20      # 頻帶能量的下限 ε

BAND_COLUMNS = [f"band_{band:02d}_db" for band in range(1, N_BANDS + 1)]
FEATURE_COLUMNS = [*BAND_COLUMNS, "loudness_db"]


def power_spectrum(signal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Welch 法：每段 1 秒乘上 Hann 窗、每次往後挪半段，回傳頻率（每 1 Hz 一個）和功率頻譜。"""
    if signal.size < SEGMENT_SAMPLES:
        raise ValueError(f"訊號至少要 {SEGMENT_SAMPLES} 點（1 秒），實際 {signal.size} 點")
    return welch(signal, fs=SAMPLE_RATE, nperseg=SEGMENT_SAMPLES, noverlap=OVERLAP_SAMPLES)


def band_index(frequencies: np.ndarray) -> np.ndarray:
    """每個頻率屬於第幾個頻帶（0 起算）：頻帶包含下緣、不包含上緣，最後一個頻帶另外包含 20,000 Hz。

    範圍外的頻率是 -1。
    """
    index = np.searchsorted(BAND_EDGES, frequencies, side="right") - 1
    index[frequencies == RANGE_HIGH] = N_BANDS - 1
    index[(frequencies < RANGE_LOW) | (frequencies > RANGE_HIGH)] = -1
    return index


def band_energies(signal: np.ndarray) -> np.ndarray:
    """每個頻帶的能量 E_b：頻帶內每個頻率的能量加總，還沒套用下限。"""
    frequencies, power = power_spectrum(signal)
    index = band_index(frequencies)
    in_range = index >= 0
    frequency_step = frequencies[1] - frequencies[0]
    return np.bincount(index[in_range], weights=power[in_range] * frequency_step, minlength=N_BANDS)


def compute_features(signal: np.ndarray) -> np.ndarray:
    """回傳 31 個特徵，順序同 FEATURE_COLUMNS。

    能量低於下限 ENERGY_FLOOR 的頻帶用下限代替，並發出警告。
    """
    energies = band_energies(signal)
    below_floor = energies < ENERGY_FLOOR
    if below_floor.any():
        warnings.warn(f"{int(below_floor.sum())} 個頻帶的能量低於下限 {ENERGY_FLOOR:g}，用下限代替", stacklevel=2)
    energies = np.maximum(energies, ENERGY_FLOOR)
    total = energies.sum()
    return np.append(10 * np.log10(energies / total), 10 * np.log10(total))
