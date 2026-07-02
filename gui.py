import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from queue import Queue, Empty
from typing import Optional

from renamer import (
    get_files,
    start_rename_thread,
    RenameResult,
    ProgressUpdate,
)


class FileRenamerGUI:
    """Tkinter GUI for the file renaming utility."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("File Renamer")
        self.root.resizable(False, False)

        self.folder_path: Optional[str] = None
        self.progress_queue: Queue = Queue()

        self._build_widgets()

    def _build_widgets(self) -> None:
        """Create and arrange all GUI widgets."""
        frame = ttk.Frame(self.root, padding=20)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Button(frame, text="Select Folder", command=self._select_folder).grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )

        self.folder_label = ttk.Label(frame, text="No folder selected", width=60)
        self.folder_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.rename_button = ttk.Button(
            frame, text="Rename Files", command=self._start_rename, state="disabled"
        )
        self.rename_button.grid(row=1, column=0, columnspan=2, pady=10)

        self.progress_var = tk.IntVar(value=0)
        self.progress_bar = ttk.Progressbar(
            frame, orient="horizontal", length=400, mode="determinate",
            variable=self.progress_var,
        )
        self.progress_bar.grid(row=2, column=0, columnspan=2, pady=5)

        self.status_label = ttk.Label(frame, text="Ready")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=5)

    def _select_folder(self) -> None:
        """Open a folder selection dialog and update the UI."""
        folder = filedialog.askdirectory(title="Select a folder")
        if folder:
            self.folder_path = folder
            self.folder_label.config(text=folder)
            self.rename_button.config(state="normal")
        else:
            messagebox.showerror("No Folder", "No folder was selected. Please select a folder to continue.")

    def _start_rename(self) -> None:
        """Validate the folder and launch the rename operation in a background thread."""
        if not self.folder_path:
            messagebox.showerror("No Folder", "Please select a folder first.")
            return

        files = get_files(self.folder_path)
        if not files:
            messagebox.showinfo("Empty Folder", "The selected folder contains no files to rename.")
            return

        self.rename_button.config(state="disabled")
        self.progress_var.set(0)
        self.progress_bar.config(maximum=len(files))
        self.status_label.config(text=f"Renaming 0 of {len(files)} files...")

        thread, self._result_container = start_rename_thread(
            self.folder_path, self.progress_queue
        )
        self.root.after(100, self._poll_queue, thread, len(files))

    def _poll_queue(self, thread: "threading.Thread", total: int) -> None:
        """Poll the progress queue and update the UI. Reschedules itself while thread is alive."""
        try:
            while True:
                update: ProgressUpdate = self.progress_queue.get_nowait()
                self.progress_var.set(update.current)
                self.status_label.config(
                    text=f"Renaming {update.current} of {total} files: {update.filename}"
                )
        except Empty:
            pass

        if thread.is_alive():
            self.root.after(100, self._poll_queue, thread, total)
        else:
            self._on_rename_complete()

    def _on_rename_complete(self) -> None:
        """Display the completion summary dialog and re-enable the rename button."""
        self.progress_var.set(self.progress_bar.cget("maximum"))
        result: RenameResult = self._result_container[0] if self._result_container else RenameResult()
        self.status_label.config(text="Complete")

        summary_parts = [
            f"Total files found: {result.total}",
            f"Successfully renamed: {result.renamed}",
            f"Skipped: {result.skipped}",
        ]
        if result.errors:
            summary_parts.append("")
            summary_parts.append("Errors:")
            summary_parts.extend(f"  - {err}" for err in result.errors)

        messagebox.showinfo("Rename Complete", "\n".join(summary_parts))
        self.rename_button.config(state="normal")
