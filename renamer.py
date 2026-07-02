from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, field
from queue import Queue
from threading import Thread
from enum import Enum, auto


class RenameStatus(Enum):
    SUCCESS = auto()
    SKIPPED = auto()
    ERROR = auto()


@dataclass
class RenameResult:
    total: int = 0
    renamed: int = 0
    skipped: int = 0
    errors: List[str] = field(default_factory=list)


@dataclass
class ProgressUpdate:
    current: int
    total: int
    filename: str
    status: RenameStatus
    message: str = ""


def get_files(folder_path: str) -> List[Path]:
    """Return all files in a folder, sorted alphabetically. Ignores subdirectories."""
    path = Path(folder_path)
    files = [f for f in path.iterdir() if f.is_file()]
    files.sort(key=lambda f: f.name)
    return files


def generate_new_name(file: Path, index: int, digits: int = 3, separator: str = "_") -> str:
    """Generate a new filename with a zero-padded sequential prefix."""
    prefix = str(index + 1).zfill(digits)
    return f"{prefix}{separator}{file.name}"


def rename_file(file: Path, new_name: str) -> None:
    """Rename a single file to the given new name within the same directory."""
    file.rename(file.with_name(new_name))


def process_files(
    files: List[Path],
    start_number: int = 1,
    digits: int = 3,
    separator: str = "_",
    progress_queue: Optional[Queue] = None,
) -> RenameResult:
    """Rename a list of files with sequential prefixes. Sends progress updates via queue if provided."""
    result = RenameResult(total=len(files))

    for i, file in enumerate(files):
        try:
            new_name = generate_new_name(file, i + start_number - 1, digits, separator)
            target_path = file.with_name(new_name)
            if target_path.exists():
                raise FileExistsError(f"Target file already exists: {new_name}")
            rename_file(file, new_name)
            result.renamed += 1
            if progress_queue:
                progress_queue.put(ProgressUpdate(
                    current=i + 1, total=len(files),
                    filename=file.name, status=RenameStatus.SUCCESS,
                ))
        except (PermissionError, OSError, FileExistsError) as e:
            result.skipped += 1
            result.errors.append(f"{file.name}: {e!s}")
            if progress_queue:
                progress_queue.put(ProgressUpdate(
                    current=i + 1, total=len(files),
                    filename=file.name, status=RenameStatus.SKIPPED,
                    message=str(e),
                ))

    return result


def process_files_threaded(
    folder_path: str,
    progress_queue: Queue,
    start_number: int = 1,
    digits: int = 3,
    separator: str = "_",
) -> RenameResult:
    """Run the full rename pipeline (enumerate + rename) synchronously."""
    files = get_files(folder_path)
    return process_files(files, start_number, digits, separator, progress_queue)


def start_rename_thread(
    folder_path: str,
    progress_queue: Queue,
    start_number: int = 1,
    digits: int = 3,
    separator: str = "_",
) -> tuple[Thread, list[RenameResult]]:
    """Start a background thread to perform renaming. Returns (thread, result_container)."""
    result_container: list[RenameResult] = []

    def target():
        result = process_files_threaded(
            folder_path, progress_queue, start_number, digits, separator
        )
        result_container.append(result)

    thread = Thread(target=target, daemon=True)
    thread.start()
    return thread, result_container
