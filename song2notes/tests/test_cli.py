import subprocess
import sys

from song2notes import __version__


def test_version_constant():
    assert __version__ == "0.1.0"


def test_module_runs_version():
    result = subprocess.run(
        [sys.executable, "-m", "song2notes", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )

    assert result.stdout.strip() == "song2notes 0.1.0"


def test_record_stub_output():
    result = subprocess.run(
        [sys.executable, "-m", "song2notes", "record"],
        capture_output=True,
        text=True,
        check=True,
    )

    lines = result.stdout.strip().splitlines()

    assert lines == [
        "Chords: G C D Em",
        "Key: G major",
    ]