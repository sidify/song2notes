from dataclasses import dataclass
import select
import sys
import time

import numpy as np
import sounddevice as sd

from song2notes.errors import MicrophoneAccessError, NoMicrophoneError, RecordingError


MAX_RECORD_SECONDS = 60
MIN_RECORD_SECONDS = 5
CHANNELS = 1
DEFAULT_SAMPLE_RATE = 22050


@dataclass(frozen=True)
class AudioBuffer:
    samples: np.ndarray
    sample_rate: int
    duration_seconds: float


def validate_default_microphone() -> None:
    try:
        default_input = sd.default.device[0]

        if default_input is None or default_input < 0:
            raise NoMicrophoneError()

        device_info = sd.query_devices(default_input)

        if device_info.get("max_input_channels", 0) < 1:
            raise NoMicrophoneError()

    except NoMicrophoneError:
        raise
    except Exception as exc:
        raise MicrophoneAccessError() from exc


def _enter_was_pressed() -> bool:
    readable, _, _ = select.select([sys.stdin], [], [], 0)

    if readable:
        sys.stdin.readline()
        return True

    return False


def _print_recording_status(elapsed: float) -> None:
    remaining = max(0.0, MAX_RECORD_SECONDS - elapsed)

    status = f"Recording {elapsed:04.1f}s / {MAX_RECORD_SECONDS}s | Press Enter to stop"

    # Keep the line short so it does not wrap in normal terminals.
    status = status[:70]

    # Plain carriage return only. No ANSI escape codes.
    sys.stdout.write("\r" + status.ljust(70))
    sys.stdout.flush()


def record_audio() -> AudioBuffer:
    """
    Record from the default microphone until the user presses Enter,
    or until MAX_RECORD_SECONDS is reached.

    Audio is kept in memory only.
    No files are written.
    """
    validate_default_microphone()

    stop_reason = "maximum time reached"
    chunks: list[np.ndarray] = []
    start_time = time.monotonic()

    try:
        with sd.InputStream(
            samplerate=DEFAULT_SAMPLE_RATE,
            channels=CHANNELS,
            dtype="float32",
        ) as stream:
            while True:
                elapsed = time.monotonic() - start_time

                if elapsed >= MAX_RECORD_SECONDS:
                    break

                if _enter_was_pressed():
                    stop_reason = "stopped by user"
                    break

                _print_recording_status(elapsed)

                frames_to_read = int(DEFAULT_SAMPLE_RATE * 0.25)
                chunk, overflowed = stream.read(frames_to_read)

                if overflowed:
                    pass

                chunks.append(np.asarray(chunk, dtype=np.float32))

        # Clear the recording status line without ANSI escape codes.
        sys.stdout.write("\r" + " " * 70 + "\r")
        sys.stdout.write(f"Recording complete: {stop_reason}.\n")
        sys.stdout.flush()

    except Exception as exc:
        raise RecordingError() from exc

    duration_seconds = time.monotonic() - start_time

    if duration_seconds < MIN_RECORD_SECONDS:
        raise RecordingError()

    if not chunks:
        raise RecordingError()

    samples = np.concatenate(chunks, axis=0).reshape(-1).astype(np.float32)

    return AudioBuffer(
        samples=samples,
        sample_rate=DEFAULT_SAMPLE_RATE,
        duration_seconds=float(duration_seconds),
    )