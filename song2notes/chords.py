from dataclasses import dataclass

import librosa
import numpy as np

from song2notes.preprocess import PreprocessedAudio


PITCH_CLASS_NAMES_SHARP = [
    "C",
    "Db",
    "D",
    "Eb",
    "E",
    "F",
    "Gb",
    "G",
    "Ab",
    "A",
    "Bb",
    "B",
]


@dataclass(frozen=True)
class ChordAnalysisResult:
    chords: list[str]
    confidence: float
    low_confidence: bool
    window_chords: list[str]


def chord_name(root: int, quality: str) -> str:
    name = PITCH_CLASS_NAMES_SHARP[root % 12]

    if quality == "minor":
        return f"{name}m"

    return name


def triad_template(root: int, quality: str) -> np.ndarray:
    template = np.zeros(12, dtype=np.float32)
    template[root % 12] = 1.0

    if quality == "major":
        template[(root + 4) % 12] = 1.0
        template[(root + 7) % 12] = 1.0
    elif quality == "minor":
        template[(root + 3) % 12] = 1.0
        template[(root + 7) % 12] = 1.0
    else:
        raise ValueError(f"Unsupported chord quality: {quality}")

    return template


def score_chroma_against_triads(chroma_vector: np.ndarray) -> tuple[str, float, float]:
    chroma = np.asarray(chroma_vector, dtype=np.float32)

    if chroma.size != 12:
        raise ValueError("chroma_vector must have 12 values")

    norm = float(np.linalg.norm(chroma))

    if norm > 0:
        chroma = chroma / norm

    candidates = []

    for root in range(12):
        for quality in ["major", "minor"]:
            template = triad_template(root, quality)
            template = template / np.linalg.norm(template)
            score = float(np.dot(chroma, template))
            candidates.append((score, chord_name(root, quality)))

    candidates.sort(reverse=True, key=lambda item: item[0])

    best_score, best_name = candidates[0]
    second_score = candidates[1][0]

    margin = best_score - second_score
    confidence = max(0.0, min(1.0, best_score))

    return best_name, confidence, margin


def dedupe_consecutive_chords(chords: list[str]) -> list[str]:
    result = []

    for chord in chords:
        if not result or result[-1] != chord:
            result.append(chord)

    return result

def smooth_isolated_chords(chords: list[str]) -> list[str]:
    if len(chords) < 3:
        return chords

    smoothed = chords.copy()

    for index in range(1, len(chords) - 1):
        previous_chord = chords[index - 1]
        current_chord = chords[index]
        next_chord = chords[index + 1]

        if previous_chord == next_chord and current_chord != previous_chord:
            smoothed[index] = previous_chord

    return smoothed

def analyze_chords(audio: PreprocessedAudio, quality_report=None) -> ChordAnalysisResult:
    samples = audio.analysis
    sample_rate = audio.sample_rate
    #harmonic, _ = librosa.effects.hpss(window.astype(np.float32))

    window_seconds = 2.0
    window_size = int(sample_rate * window_seconds)

    window_chords = []
    confidences = []

    for start in range(0, len(samples) - window_size + 1, window_size):
        window = samples[start : start + window_size]

        if window.size == 0:
            continue

        window = window.astype(np.float32)

        try:
            harmonic, _ = librosa.effects.hpss(window)

            chroma = librosa.feature.chroma_cqt(
                y=harmonic,
                sr=sample_rate,
            )

        except Exception:
            chroma = librosa.feature.chroma_stft(
                y=window,
                sr=sample_rate,
            )

        mean_chroma = np.mean(chroma, axis=1)

        name, confidence, margin = score_chroma_against_triads(mean_chroma)

        adjusted_confidence = confidence

        if quality_report is not None:
            if quality_report.input_level in {"Low", "Clipping"}:
                adjusted_confidence *= 0.75
            if quality_report.noise_level == "High":
                adjusted_confidence *= 0.75

        window_chords.append(name)
        confidences.append(adjusted_confidence)

    if not window_chords:
        window_chords = ["C"]
        confidences = [0.0]

    # final_chords = dedupe_consecutive_chords(window_chords)
    smoothed_window_chords = smooth_isolated_chords(window_chords)
    final_chords = dedupe_consecutive_chords(smoothed_window_chords)
    average_confidence = float(np.mean(confidences)) if confidences else 0.0

    return ChordAnalysisResult(
        chords=final_chords,
        confidence=average_confidence,
        low_confidence=average_confidence < 0.55,
        window_chords=window_chords,
    )