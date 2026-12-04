"""Windows distribution entry point."""
import sys


def verify_package():
    """Exercise the actual Tk window, preview and PDF writer in the frozen app."""
    import tkinter as tk
    from app import Studio
    from artwork import save_pdf

    root = tk.Tk()
    try:
        studio = Studio(root)
        studio.editor.insert("1.0", "検査 001 · Inspección")
        root.update()
        studio.refresh()
        root.update()
        if not root.winfo_ismapped() or studio.image is None:
            raise RuntimeError("Window or preview failed to initialize")
        save_pdf(studio.image, "smoke-label.pdf")
    finally:
        root.destroy()


if __name__ == "__main__":
    if sys.argv[1:] == ["--smoke-test"]:
        import traceback
        from pathlib import Path

        try:
            verify_package()
        except Exception:
            Path("smoke-error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            sys.exit(1)
    else:
        from app import main
        main()
