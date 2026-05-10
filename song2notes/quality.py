from dataclasses import dataclass

import numpy as np

from song2notes.preprocess import PreprocessedAudio


@dataclass(frozen=True)
class QualityReport:
    input_level: str
    noise_level: str
    rms: float
    peak: float
    silence_ratio: float
    noise_floor: float


def analyze_quality(audio: PreprocessedAudio) -> QualityReport:
    samples = np.asarray(audio.raw, dtype=np.float32)

    if samples.size == 0:
        return QualityReport(
            input_level="Low",
            noise_level="High",
            rms=0.0,
            peak=0.0,
            silence_ratio=1.0,
            noise_floor=0.0,
        )

    abs_samples = np.abs(samples)

    rms = float(np.sqrt(np.mean(samples**2)))
    peak = float(np.max(abs_samples))
    silence_ratio = float(np.mean(abs_samples < 0.01))

    frame_size = max(1, audio.sample_rate // 10)
    frame_rms_values = []

    for start in range(0, len(samples), frame_size):
        frame = samples[start : start + frame_size]
        if frame.size:
            frame_rms_values.append(float(np.sqrt(np.mean(frame**2))))

    noise_floor = float(np.percentile(frame_rms_values, 20)) if frame_rms_values else 0.0

    if rms < 0.01 or silence_ratio > 0.8:
        input_level = "Low"
    elif peak >= 0.98:
        input_level = "Clipping"
    elif peak > 0.85:
        input_level = "High"
    else:
        input_level = "Normal"

    if rms <= 0:
        noise_level = "High"
    else:
        ratio = noise_floor / rms

        if ratio < 0.25:
            noise_level = "Low"
        elif ratio < 0.55:
            noise_level = "Moderate"
        else:
            noise_level = "High"

    return QualityReport(
        input_level=input_level,
        noise_level=noise_level,
        rms=rms,
        peak=peak,
        silence_ratio=silence_ratio,
        noise_floor=noise_floor,
    )
