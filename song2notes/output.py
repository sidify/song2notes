from dataclasses import dataclass


@dataclass(frozen=True)
class AnalysisResult:
    chords: list[str]
    key: str
    chord_confidence: float
    key_confidence: float
    low_chord_confidence: bool
    low_vocal_pitch_confidence: bool
    input_level: str
    noise_level: str
    reliable_vocal_pitch_frames: int


def format_normal_result(result: AnalysisResult) -> list[str]:
    chords_line = "Chords: " + " ".join(result.chords)
    key_line = "Key: " + result.key

    if result.low_chord_confidence:
        chords_line += " (Low confidence)"

    if result.low_vocal_pitch_confidence:
        key_line += " (Low confidence)"

    return [chords_line, key_line]


def format_verbose_result(result: AnalysisResult) -> list[str]:
    lines = format_normal_result(result)

    lines.extend(
        [
            f"Chord confidence: {round(result.chord_confidence * 100)}%",
            f"Key confidence: {round(result.key_confidence * 100)}%",
            f"Input level: {result.input_level}",
            f"Noise level: {result.noise_level}",
            f"Reliable vocal pitch frames: {result.reliable_vocal_pitch_frames}",
        ]
    )

    return lines