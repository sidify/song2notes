from dataclasses import dataclass

import librosa
import numpy as np

from song2notes.preprocess import PreprocessedAudio


@dataclass(frozen=True)
class PitchAnalysisResult:
    pitch_classes: list[int]
    reliable_frame_count: int
    confidence: float
    low_confidence: bool


def frequency_to_midi(frequency_hz: float) -> float:
    return 69 + 12 * np.log2(frequency_hz / 440.0)


def midi_to_pitch_class(midi_note: float) -> int:
    return int(round(midi_note)) % 12


def frequencies_to_pitch_classes(frequencies) -> list[int]:
    pitch_classes = []

    for frequency in frequencies:
        if frequency is None:
            continue

        if not np.isfinite(frequency):
            continue

        if frequency < 80 or frequency > 1000:
            continue

        midi = frequency_to_midi(float(frequency))
        pitch_classes.append(midi_to_pitch_class(midi))

    return pitch_classes


def extract_vocal_pitch(audio: PreprocessedAudio, quality_report=None) -> PitchAnalysisResult:
    samples = audio.analysis

    try:
        frequencies = librosa.yin(
            samples.astype(np.float32),
            fmin=80,
            fmax=1000,
            sr=audio.sample_rate,
        )
    except Exception:
        return PitchAnalysisResult(
            pitch_classes=[],
            reliable_frame_count=0,
            confidence=0.0,
            low_confidence=True,
        )

    pitch_classes = frequencies_to_pitch_classes(frequencies)
    reliable_count = len(pitch_classes)

    confidence = min(1.0, reliable_count / 100.0)

    if quality_report is not None:
        if quality_report.input_level in {"Low", "Clipping"}:
            confidence *= 0.75
        if quality_report.noise_level == "High":
            confidence *= 0.75

    return PitchAnalysisResult(
        pitch_classes=pitch_classes,
        reliable_frame_count=reliable_count,
        confidence=confidence,
        low_confidence=confidence < 0.4,
    )