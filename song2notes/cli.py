import argparse
import sys

from song2notes import __version__
from song2notes.errors import Song2NotesError, user_message_for_error
from song2notes.pipeline import run_recording_workflow
from song2notes.progress import AnalysisProgress


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="song2notes",
        description="Estimate chords and vocal key from a 30-second microphone recording.",
    )

    parser.add_argument(
        "--version",
        action="store_true",
        help="Show version and exit.",
    )

    subparsers = parser.add_subparsers(dest="command")

    record_parser = subparsers.add_parser(
        "record",
        help="Record from the default microphone until Enter is pressed, up to 60 seconds.",
    )

    record_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show diagnostics after the result.",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.version:
        print(f"song2notes {__version__}")
        return

    if args.command == "record":
        try:
            with AnalysisProgress(enabled=True) as progress:
                lines = run_recording_workflow(
                    verbose=args.verbose,
                    progress=progress,
                )
        except Song2NotesError as error:
            print(user_message_for_error(error), file=sys.stderr)
            raise SystemExit(1)

        for line in lines:
            print(line)

        return

    parser.print_help()