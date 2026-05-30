import asyncio
import os
import threading
from tkinter import filedialog, messagebox
from typing import Optional
import customtkinter as ctk
from models import BusinessResult
from scraper.engine import ScraperEngine
from utils.geo import detect_location
from utils.export import save_to_json, save_to_csv


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Google Maps Business Scraper")
        self.geometry("1024x768")
        self.minsize(800, 600)

        self.results: list[BusinessResult] = []
        self.scraper: Optional[ScraperEngine] = None

        self._build_ui()
        self._auto_detect_location()

    def _build_ui(self):
        input_frame = ctk.CTkFrame(self)
        input_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(input_frame, text="Keyword:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.keyword_entry = ctk.CTkEntry(input_frame, placeholder_text="e.g., plumbers, dentists")
        self.keyword_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew", columnspan=2)

        ctk.CTkLabel(input_frame, text="Location:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.location_entry = ctk.CTkEntry(input_frame, placeholder_text="City or auto-detect")
        self.location_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.use_geo_var = ctk.BooleanVar(value=True)
        self.use_geo_check = ctk.CTkCheckBox(
            input_frame, text="Use My Location", variable=self.use_geo_var,
            command=self._toggle_geo
        )
        self.use_geo_check.grid(row=1, column=2, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(input_frame, text="Max Results:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.max_results_var = ctk.StringVar(value="20")
        self.max_results_menu = ctk.CTkOptionMenu(
            input_frame, values=["10", "20", "50", "100"], variable=self.max_results_var
        )
        self.max_results_menu.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        btn_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, columnspan=3, pady=10)

        self.scrape_btn = ctk.CTkButton(btn_frame, text="\u25b6 Start Scraping", command=self._start_scrape)
        self.scrape_btn.pack(side="left", padx=5)

        self.cancel_btn = ctk.CTkButton(btn_frame, text="\u2716 Cancel", command=self._cancel_scrape, state="disabled")
        self.cancel_btn.pack(side="left", padx=5)

        self.export_btn = ctk.CTkButton(btn_frame, text="\U0001f4be Export CSV", command=self._export_csv, state="disabled")
        self.export_btn.pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ["#", "Name", "Phone", "Website", "Address", "Rating"]
        header_frame = ctk.CTkFrame(table_frame)
        header_frame.pack(fill="x")
        for col, title in enumerate(columns):
            ctk.CTkLabel(
                header_frame, text=title, font=ctk.CTkFont(weight="bold")
            ).pack(side="left", padx=4, pady=2, expand=True, fill="x")

        self.table_frame = ctk.CTkScrollableFrame(table_frame)
        self.table_frame.pack(fill="both", expand=True)

        self.status_var = ctk.StringVar(value="Ready")
        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 5))
        self.progress_bar.set(0)

        status_label = ctk.CTkLabel(self, textvariable=self.status_var, anchor="w")
        status_label.pack(fill="x", padx=10, pady=(0, 10))

        input_frame.grid_columnconfigure(1, weight=1)

    def _toggle_geo(self):
        if self.use_geo_var.get():
            self.location_entry.configure(state="disabled")
            self._auto_detect_location()
        else:
            self.location_entry.configure(state="normal")

    def _auto_detect_location(self):
        def _detect():
            loc = detect_location()
            if loc and loc.get("city"):
                self.after(0, lambda: self.location_entry.configure(placeholder_text=loc["city"]))
        threading.Thread(target=_detect, daemon=True).start()

    def _start_scrape(self):
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Input Required", "Please enter a keyword.")
            return

        for w in self.table_frame.winfo_children():
            w.destroy()
        self.results.clear()

        self.scrape_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.export_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.status_var.set("Detecting location...")

        self.scraper = ScraperEngine(headless=True)
        max_results = int(self.max_results_var.get())
        threading.Thread(
            target=self._run_scrape,
            args=(keyword, max_results),
            daemon=True,
        ).start()

    def _resolve_location(self) -> str:
        location = ""
        if self.use_geo_var.get():
            try:
                loc = detect_location()
                if loc and loc.get("city"):
                    location = loc["city"]
            except Exception:
                pass
            if not location:
                location = self.location_entry.get().strip() or self.location_entry.cget("placeholder_text") or ""
        else:
            location = self.location_entry.get().strip()
        return location

    def _run_scrape(self, keyword: str, max_results: int):
        location = self._resolve_location()
        if not location:
            self.after(0, lambda: messagebox.showwarning("Input Required", "Please enter a location."))
            self.after(0, lambda: self.scrape_btn.configure(state="normal"))
            self.after(0, lambda: self.cancel_btn.configure(state="disabled"))
            return

        async def _scrape():
            def on_result(result: BusinessResult):
                self.after(0, self._add_result_row, result)

            results = await self.scraper.search(
                keyword=keyword,
                location=location,
                max_results=max_results,
                on_result=on_result,
            )
            self.after(0, self._on_scrape_done, results)

        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_scrape())
        except Exception as e:
            self.after(0, self._on_scrape_error, str(e))

    def _add_result_row(self, result: BusinessResult):
        self.results.append(result)
        row_frame = ctk.CTkFrame(self.table_frame)
        row_frame.pack(fill="x", padx=2, pady=1)
        values = [
            str(len(self.results)),
            result.name,
            result.phone,
            result.website,
            result.address,
            f"{result.rating} ({result.review_count})" if result.rating is not None else "",
        ]
        for val in values:
            ctk.CTkLabel(row_frame, text=val, anchor="w").pack(side="left", padx=4, pady=1, expand=True, fill="x")
        self.status_var.set(f"Scraped {len(self.results)} results...")
        max_r = int(self.max_results_var.get())
        self.progress_bar.set(min(len(self.results) / max_r, 1.0) if max_r > 0 else 0)

    def _on_scrape_done(self, results: list[BusinessResult]):
        self.scrape_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.export_btn.configure(state="normal" if results else "disabled")
        self.status_var.set(f"Done \u2014 {len(results)} results found")
        self.progress_bar.set(1.0)

    def _on_scrape_error(self, error_msg: str):
        self.scrape_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.status_var.set(f"Error: {error_msg}")
        messagebox.showerror("Scrape Error", error_msg)

    def _cancel_scrape(self):
        if self.scraper:
            self.scraper.stop()
        self.status_var.set("Cancelled")
        self.scrape_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")

    def _export_csv(self):
        if not self.results:
            return
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not filepath:
            return
        try:
            if filepath.endswith(".json"):
                save_to_json(self.results, filepath)
            else:
                save_to_csv(self.results, filepath)
            self.status_var.set(f"Exported to {os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
