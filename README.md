# File Renamer

A lightweight Python desktop utility that renames every file within a user-selected folder by adding a sequential numeric prefix while preserving each file's original name and extension.

## Features

- **Folder selection** via native OS dialog
- **Sequential numbering** — three-digit zero-padded prefix (`001_`, `002_`, ..., `999_`)
- **Alphabetical sorting** before renaming
- **Subfolder exclusion** — processes only direct files
- **Real-time progress** — progress bar and status label during processing
- **Completion summary** — dialog showing total, renamed, skipped, and errors
- **Error resilience** — skips problematic files without aborting the batch

## Requirements

- Python 3.10 or later
- No external dependencies — uses only the Python standard library

## Installation

1. Ensure Python 3.10+ is installed:
   ```bash
   python --version
   ```
2. Clone or download the project:
   ```bash
   git clone https://github.com/yourusername/file-renamer.git
   cd file-renamer
   ```
3. No additional packages to install — the application uses only standard library modules.

## Usage

Run the application from the project root:

```bash
python main.py
```

1. Click **Select Folder** and choose a directory containing files to rename.
2. Click **Rename Files** to start the operation.
3. Watch the progress bar and status updates.
4. Review the completion summary dialog.

## Project Structure

```
file-renamer/
├── main.py          # Entry point — launches the tkinter app
├── gui.py           # GUI layer — widgets, event handling, queue polling
├── renamer.py       # Core logic — file enumeration, renaming, threading
├── .gitignore       # Python/tkinter project ignore rules
└── README.md        # This file

```

## Architecture

The application follows a clean **three-tier separation of concerns**:

- **`main.py`** — Bootstrap entry point that creates the tkinter root window and launches the GUI.
- **`gui.py`** — Presentation layer using `tkinter`. Handles all user interaction: folder selection, button clicks, progress display, and summary dialogs. Polls a `queue.Queue` every 100ms for thread-safe progress updates.
- **`renamer.py`** — Business logic independent of the GUI. Provides file enumeration (`get_files`), sequential renaming (`process_files`), and a threading wrapper (`start_rename_thread`) that runs the rename pipeline in a background `threading.Thread`.

## Technologies

| Technology       | Purpose                             |
| ---------------- | ----------------------------------- |
| Python 3.10+     | Runtime language                    |
| tkinter / ttk    | GUI framework                       |
| pathlib.Path     | Cross-platform file operations      |
| threading.Thread | Background processing               |
| queue.Queue      | Thread-safe progress communication  |
| dataclasses      | Result and progress data containers |
