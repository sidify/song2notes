from dataclasses import dataclass

import numpy as np

from song2notes.audio import AudioBuffer


@dataclass(frozen=True)
class PreprocessedAudio:
    raw: np.ndarray
    analysis: np.ndarray
    sample_rate: int
    duration_seconds: float


def _to_mono(samples: np.ndarray) -> np.ndarray:
    samples = np.asarray(samples, dtype=np.float32)

    if samples.ndim == 1:
        return samples.copy()

    return samples.mean(axis=1).astype(np.float32)


def preprocess_audio(audio_buffer: AudioBuffer) -> PreprocessedAudio:
    mono = _to_mono(audio_buffer.samples)

    raw = mono.copy()
    analysis = mono.copy()

    analysis = analysis - float(np.mean(analysis))

    peak = float(np.max(np.abs(analysis))) if analysis.size else 0.0

    if peak > 0:
        analysis = analysis / peak

    analysis = np.nan_to_num(analysis).astype(np.float32)

    return PreprocessedAudio(
        raw=raw.astype(np.float32),
        analysis=analysis,
        sample_rate=audio_buffer.sample_rate,
        duration_seconds=audio_buffer.duration_seconds,
    )