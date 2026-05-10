from dataclasses import dataclass

import numpy as np

from song2notes.pitch import PitchAnalysisResult


KEY_NAMES_SHARP = [
    "C",
    "C#",
    "D",
    "D#",
    "E",
    "F",
    "F#",
    "G",
    "G#",
    "A",
    "A#",
    "B",
]

MAJOR_PROFILE = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
    dtype=np.float32,
)

MINOR_PROFILE = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17],
    dtype=np.float32,
)


@dataclass(frozen=True)
class KeyAnalysisResult:
    key: str
    confidence: float
    low_confidence: bool
    ambiguous: bool


def _normalize(vector: np.ndarray) -> np.ndarray:
    total = float(np.sum(vector))

    if total <= 0:
        return vector

    return vector / total


def estimate_key(pitch_result: PitchAnalysisResult, quality_report=None) -> KeyAnalysisResult:
    histogram = np.zeros(12, dtype=np.float32)

    for pitch_class in pitch_result.pitch_classes:
        histogram[pitch_class % 12] += 1.0

    if np.sum(histogram) <= 0:
        histogram[0] = 1.0

    histogram = _normalize(histogram)

    scores = []

    for root in range(12):
        major_profile = np.roll(MAJOR_PROFILE, root)
        minor_profile = np.roll(MINOR_PROFILE, root)

        major_score = float(np.dot(histogram, _normalize(major_profile)))
        minor_score = float(np.dot(histogram, _normalize(minor_profile)))

        scores.append((major_score, root, "major"))
        scores.append((minor_score, root, "minor"))

    scores.sort(reverse=True, key=lambda item: item[0])

    best_score, best_root, best_quality = scores[0]
    second_score, second_root, second_quality = scores[1]

    best_name = f"{KEY_NAMES_SHARP[best_root]} {best_quality}"
    second_name = f"{KEY_NAMES_SHARP[second_root]} {second_quality}"

    margin = best_score - second_score
    confidence = min(1.0, max(0.0, margin * 10.0)) * pitch_result.confidence

    ambiguous = margin < 0.015

    if ambiguous:
        key_name = f"{best_name} / {second_name}"
    else:
        key_name = best_name

    low_confidence = confidence < 0.4 or pitch_result.low_confidence

    return KeyAnalysisResult(
        key=key_name,
        confidence=confidence,
        low_confidence=low_confidence,
        ambiguous=ambiguous,
    )