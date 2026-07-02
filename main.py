import tkinter as tk

from gui import FileRenamerGUI


def main() -> None:
    """Launch the File Renamer application."""
    root = tk.Tk()
    FileRenamerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
