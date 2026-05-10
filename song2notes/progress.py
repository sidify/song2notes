from rich.progress import (
    Progress,
    BarColumn,
    TextColumn,
    TimeElapsedColumn,
    SpinnerColumn,
)


class AnalysisProgress:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._progress = None
        self._task_id = None

    def __enter__(self):
        if self.enabled:
            self._progress = Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                transient=True,
            )
            self._progress.__enter__()
            self._task_id = self._progress.add_task("Analyzing audio", total=100)

        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self._progress is not None:
            self._progress.__exit__(exc_type, exc_value, traceback)

    def update(self, stage: str, percent: int) -> None:
        if not self.enabled or self._progress is None or self._task_id is None:
            return

        self._progress.update(
            self._task_id,
            completed=percent,
            description=f"Analyzing: {stage}",
        )