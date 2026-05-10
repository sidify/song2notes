class Song2NotesError(Exception):
    """Base class for known song2notes errors."""


class NoMicrophoneError(Song2NotesError):
    """Raised when no default microphone is found."""


class MicrophoneAccessError(Song2NotesError):
    """Raised when the default microphone cannot be accessed."""


class RecordingError(Song2NotesError):
    """Raised when recording fails."""


class AnalysisError(Song2NotesError):
    """Raised when analysis fails."""


def user_message_for_error(error: Song2NotesError) -> str:
    if isinstance(error, NoMicrophoneError):
        return "Error: No default microphone found."

    if isinstance(error, MicrophoneAccessError):
        return "Error: Could not access the default microphone."

    if isinstance(error, RecordingError):
        return "Error: Recording failed."

    if isinstance(error, AnalysisError):
        return "Error: Analysis failed."

    return "Error: Unknown song2notes error."