from song2notes.audio import record_audio
from song2notes.chords import analyze_chords
from song2notes.errors import AnalysisError
from song2notes.key import estimate_key
from song2notes.output import AnalysisResult, format_normal_result, format_verbose_result
from song2notes.pitch import extract_vocal_pitch
from song2notes.preprocess import preprocess_audio
from song2notes.quality import analyze_quality
from song2notes.spelling import spell_chords_for_key


def analyze_recording(audio_buffer, progress=None) -> AnalysisResult:
    try:
        if progress:
            progress.update("preprocessing", 10)

        preprocessed = preprocess_audio(audio_buffer)

        if progress:
            progress.update("quality", 25)

        quality_report = analyze_quality(preprocessed)

        if progress:
            progress.update("chords", 45)

        chord_result = analyze_chords(preprocessed, quality_report)

        if progress:
            progress.update("pitch", 65)

        pitch_result = extract_vocal_pitch(preprocessed, quality_report)

        if progress:
            progress.update("key", 85)

        key_result = estimate_key(pitch_result, quality_report)

        if progress:
            progress.update("spelling/output finalization", 100)

        spelled_chords = spell_chords_for_key(chord_result.chords, key_result.key)

        return AnalysisResult(
            chords=spelled_chords,
            key=key_result.key,
            chord_confidence=chord_result.confidence,
            key_confidence=key_result.confidence,
            low_chord_confidence=chord_result.low_confidence,
            low_vocal_pitch_confidence=key_result.low_confidence,
            input_level=quality_report.input_level,
            noise_level=quality_report.noise_level,
            reliable_vocal_pitch_frames=pitch_result.reliable_frame_count,
        )

    except AnalysisError:
        raise
    except Exception as exc:
        raise AnalysisError() from exc


def run_recording_workflow(verbose: bool, progress=None) -> list[str]:
    audio_buffer = record_audio()

    try:
        result = analyze_recording(audio_buffer, progress=progress)
    finally:
        del audio_buffer

    if verbose:
        return format_verbose_result(result)

    return format_normal_result(result)
