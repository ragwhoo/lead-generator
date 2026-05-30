import sys
import os
import subprocess
import threading
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _browser_dir() -> Path:
    return Path(os.environ.get(
        "PLAYWRIGHT_BROWSERS_PATH",
        Path.home() / "AppData" / "Local" / "ms-playwright"
    ))


def _browser_installed() -> bool:
    bd = _browser_dir()
    if not bd.exists():
        return False
    return any(p.name.startswith("chromium-") for p in bd.iterdir())


def _get_playwright_cli() -> str:
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
        candidate = os.path.join(base, "playwright.exe")
        if os.path.exists(candidate):
            return candidate
    return "playwright"


def _install_browser():
    cli = _get_playwright_cli()

    win = tk.Tk()
    win.title("Installing Browser")
    win.geometry("450x130")
    win.resizable(False, False)
    win.attributes("-topmost", True)

    tk.Label(win, text="Installing Playwright Chromium browser...").pack(pady=10)
    tk.Label(win, text="This may take a few minutes (~300MB download)", fg="gray").pack()
    progress = ttk.Progressbar(win, mode="indeterminate")
    progress.pack(pady=15, padx=20, fill="x")
    progress.start()

    result = {"ok": False}

    def _run():
        try:
            r = subprocess.run(
                [cli, "install", "chromium"],
                capture_output=True, text=True, timeout=600
            )
            result["ok"] = r.returncode == 0
        except Exception:
            result["ok"] = False
        win.after(0, win.destroy)

    threading.Thread(target=_run, daemon=True).start()
    win.mainloop()
    return result["ok"]


def main():
    if _browser_installed():
        from gui.app import App
        app = App()
        app.mainloop()
        return

    msg = (
        "This app needs the Playwright Chromium browser.\n\n"
        "Would you like to install it now?\n"
        "(~300MB download, one-time setup)"
    )
    if not messagebox.askyesno("Browser Required", msg):
        return

    ok = _install_browser()
    if not ok:
        messagebox.showerror(
            "Installation Failed",
            "Could not install Chromium automatically.\n\n"
            "Please open a terminal and run:\n"
            "  playwright install chromium\n\n"
            "Then launch the app again."
        )
        return

    messagebox.showinfo("Success", "Chromium browser installed! Launching app...")
    from gui.app import App
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
