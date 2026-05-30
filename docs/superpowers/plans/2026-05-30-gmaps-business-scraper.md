# Google Maps Business Scraper — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a desktop GUI tool that scrapes Google Maps for business names, phone numbers, websites, and addresses based on a keyword + location.

**Architecture:** Three-layer design: CustomTkinter GUI → Playwright scraper engine → JSON/CSV storage. GUI runs on the main thread, scraper in a background thread with streaming results.

**Tech Stack:** Python 3.10+, Playwright, CustomTkinter, geocoder, pytest

**Project Root:** `C:\Users\raghu\gmap-scraper`

---

### Task 1: Project scaffolding & data model

**Files:**
- Create: `requirements.txt`
- Create: `models/__init__.py`
- Create: `models/business.py`
- Create: `tests/__init__.py`
- Create: `tests/test_business.py`

- [ ] **Step 1: Create requirements.txt**

```
playwright>=1.40.0
customtkinter>=5.2.0
geocoder>=1.38.0
requests>=2.28.0
pytest>=7.0.0
```

- [ ] **Step 2: Create models/business.py with the data model**

```python
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BusinessResult:
    name: str = ""
    phone: str = ""
    website: str = ""
    address: str = ""
    rating: Optional[float] = None
    review_count: Optional[int] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "phone": self.phone,
            "website": self.website,
            "address": self.address,
            "rating": self.rating,
            "review_count": self.review_count,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "BusinessResult":
        return cls(
            name=d.get("name", ""),
            phone=d.get("phone", ""),
            website=d.get("website", ""),
            address=d.get("address", ""),
            rating=d.get("rating"),
            review_count=d.get("review_count"),
        )
```

- [ ] **Step 3: Create empty `models/__init__.py`**

```python
from .business import BusinessResult

__all__ = ["BusinessResult"]
```

- [ ] **Step 4: Write unit test for BusinessResult**

```python
import pytest
from models import BusinessResult


class TestBusinessResult:
    def test_to_dict_roundtrip(self):
        b = BusinessResult(
            name="Joe's Pizza",
            phone="555-0100",
            website="https://joespizza.com",
            address="123 Main St",
            rating=4.5,
            review_count=100,
        )
        d = b.to_dict()
        restored = BusinessResult.from_dict(d)
        assert restored == b

    def test_to_dict_with_none_values(self):
        b = BusinessResult(name="Test Biz")
        d = b.to_dict()
        assert d["rating"] is None
        assert d["review_count"] is None
```

- [ ] **Step 5: Run tests to verify passing**

Run: `pytest tests/test_business.py -v`
Expected: 2 passed

---

### Task 2: Geo location utility

**Files:**
- Create: `utils/__init__.py`
- Create: `utils/geo.py`
- Create: `tests/test_geo.py`

- [ ] **Step 1: Create empty `utils/__init__.py`**

- [ ] **Step 2: Write tests for geo detection**

```python
import pytest
from unittest.mock import patch, MagicMock
from utils.geo import detect_location, geocode_city


class TestGeo:
    @patch("utils.geo.requests.get")
    def test_detect_location_success(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"city": "New York", "loc": "40.7128,-74.0060"}
        result = detect_location()
        assert result is not None
        assert result["city"] == "New York"

    @patch("utils.geo.requests.get")
    def test_detect_location_fallback(self, mock_get):
        mock_get.return_value.status_code = 500
        result = detect_location()
        assert result == {"city": "", "loc": ""}
```

- [ ] **Step 3: Write geo utility implementation**

```python
from typing import Optional
import requests

IPAPI_URL = "https://ipapi.co/json/"


def detect_location() -> dict:
    try:
        resp = requests.get(IPAPI_URL, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "city": data.get("city", ""),
                "loc": f"{data.get('latitude', '')},{data.get('longitude', '')}",
            }
    except requests.RequestException:
        pass
    return {"city": "", "loc": ""}


def geocode_city(city_name: str) -> Optional[str]:
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city_name, "format": "json", "limit": 1},
            headers={"User-Agent": "gmap-scraper/1.0"},
            timeout=5,
        )
        if resp.status_code == 200 and resp.json():
            data = resp.json()[0]
            return f"{data['lat']},{data['lon']}"
    except requests.RequestException:
        pass
    return None
```

- [ ] **Step 4: Run tests to verify passing**

Run: `pytest tests/test_geo.py -v`
Expected: 2 passed

---

### Task 3: Export utility

**Files:**
- Create: `utils/export.py`
- Create: `tests/test_export.py`

- [ ] **Step 1: Write tests for export functions**

```python
import json
import csv
import os
import tempfile
import pytest
from models import BusinessResult
from utils.export import save_to_json, save_to_csv


class TestExport:
    @pytest.fixture
    def sample_results(self):
        return [
            BusinessResult(
                name="Biz A",
                phone="555-0001",
                website="https://a.com",
                address="1 A St",
                rating=4.0,
                review_count=50,
            ),
            BusinessResult(
                name="Biz B",
                phone="555-0002",
                website="https://b.com",
                address="2 B St",
                rating=3.5,
                review_count=20,
            ),
        ]

    def test_save_to_json(self, sample_results):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            path = f.name
        try:
            save_to_json(sample_results, path)
            with open(path, "r") as f:
                data = json.load(f)
            assert len(data) == 2
            assert data[0]["name"] == "Biz A"
        finally:
            os.unlink(path)

    def test_save_to_csv(self, sample_results):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            path = f.name
        try:
            save_to_csv(sample_results, path)
            with open(path, "r", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) == 2
            assert rows[0]["name"] == "Biz A"
        finally:
            os.unlink(path)
```

- [ ] **Step 2: Write export utility implementation**

```python
import json
import csv
from typing import List
from models import BusinessResult


def save_to_json(results: List[BusinessResult], filepath: str) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in results], f, indent=2, ensure_ascii=False)


def save_to_csv(results: List[BusinessResult], filepath: str) -> None:
    if not results:
        return
    fieldnames = list(results[0].to_dict().keys())
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(r.to_dict())
```

- [ ] **Step 3: Run tests to verify passing**

Run: `pytest tests/test_export.py -v`
Expected: 2 passed

---

### Task 4: Scraper Engine

**Files:**
- Create: `scraper/__init__.py`
- Create: `scraper/engine.py`
- Create: `tests/test_engine.py`

- [ ] **Step 1: Create empty `scraper/__init__.py`**

- [ ] **Step 2: Write scraper engine implementation**

```python
import asyncio
import random
import re
from typing import Callable, List, Optional
from playwright.async_api import async_playwright, Page
from models import BusinessResult


class ScraperEngine:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._should_stop = False

    def stop(self):
        self._should_stop = True

    async def search(
        self,
        keyword: str,
        location: str,
        max_results: int = 20,
        on_result: Optional[Callable[[BusinessResult], None]] = None,
    ) -> List[BusinessResult]:
        self._should_stop = False
        results: List[BusinessResult] = []

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=["--disable-blink-features=AutomationControlled"],
            )
            context = await browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1920, "height": 1080},
            )
            page = await context.new_page()

            query = f"{keyword} near {location}"
            url = f"https://www.google.com/maps/search/{query}"
            await page.goto(url, timeout=30000, wait_until="domcontentloaded")

            try:
                await page.wait_for_selector('div[role="feed"]', timeout=10000)
            except Exception:
                pass

            # Scroll the listings panel to load results
            for scroll_attempt in range(max_results // 5 + 2):
                if self._should_stop:
                    break
                await page.evaluate(
                    'document.querySelector("div[role=\'feed\']")?.scrollBy(0, 2000)'
                )
                await asyncio.sleep(random.uniform(1.0, 2.0))

                cards = await page.query_selector_all('a[href*="/maps/place/"]')
                if len(cards) >= max_results:
                    break

            cards = await page.query_selector_all('a[href*="/maps/place/"]')
            for i, card in enumerate(cards[:max_results]):
                if self._should_stop:
                    break
                try:
                    result = await self._extract_listing(page, card)
                    if result:
                        results.append(result)
                        if on_result:
                            on_result(result)
                except Exception:
                    continue

            await browser.close()

        return results

    async def _extract_listing(
        self, page: Page, card_element
    ) -> Optional[BusinessResult]:
        try:
            await card_element.click()
            await asyncio.sleep(random.uniform(1.0, 2.5))

            name_el = await page.query_selector("h1")
            name = await name_el.inner_text() if name_el else ""

            phone = ""
            phone_btn = await page.query_selector('button[data-item-id*="phone"]')
            if phone_btn:
                phone_data = await phone_btn.get_attribute("data-item-id")
                if phone_data:
                    phone = phone_data.replace("phone:tel:", "").strip()

            website = ""
            website_el = await page.query_selector('a[data-item-id*="website"]')
            if website_el:
                website = await website_el.get_attribute("href") or ""

            address = ""
            address_el = await page.query_selector('button[data-item-id*="address"]')
            if address_el:
                address_data = await address_el.get_attribute("data-item-id")
                if address_data:
                    address = address_data.replace("address:", "").strip()

            rating = None
            review_count = None
            rating_el = await page.query_selector('div[role="feed"] ~ div span[aria-hidden="true"]')
            if rating_el:
                rating_text = await rating_el.inner_text()
                match = re.match(r"([\d.]+)", rating_text)
                if match:
                    rating = float(match.group(1))

            if not phone and not website:
                return None

            return BusinessResult(
                name=name,
                phone=phone,
                website=website,
                address=address,
                rating=rating,
                review_count=review_count,
            )
        except Exception:
            return None
```

- [ ] **Step 3: Write a basic integration test**

```python
import pytest
from scraper.engine import ScraperEngine


class TestScraperEngine:
    def test_engine_instantiation(self):
        engine = ScraperEngine(headless=True)
        assert engine is not None

    def test_stop_flag(self):
        engine = ScraperEngine()
        assert engine._should_stop is False
        engine.stop()
        assert engine._should_stop is True
```

- [ ] **Step 4: Run tests to verify passing**

Run: `pytest tests/test_engine.py -v`
Expected: 2 passed

---

### Task 5: GUI Application

**Files:**
- Create: `gui/__init__.py`
- Create: `gui/app.py`
- Create: `main.py`

- [ ] **Step 1: Create empty `gui/__init__.py`**

- [ ] **Step 2: Write the main GUI application**

```python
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
        self._loop: Optional[asyncio.AbstractEventLoop] = None

        self._build_ui()
        self._auto_detect_location()

    def _build_ui(self):
        # Input frame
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

        self.scrape_btn = ctk.CTkButton(btn_frame, text="▶ Start Scraping", command=self._start_scrape)
        self.scrape_btn.pack(side="left", padx=5)

        self.cancel_btn = ctk.CTkButton(btn_frame, text="✖ Cancel", command=self._cancel_scrape, state="disabled")
        self.cancel_btn.pack(side="left", padx=5)

        self.export_btn = ctk.CTkButton(btn_frame, text="💾 Export CSV", command=self._export_csv, state="disabled")
        self.export_btn.pack(side="left", padx=5)

        # Results table
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ["#", "Name", "Phone", "Website", "Address", "Rating"]
        for col, title in enumerate(columns):
            ctk.CTkLabel(
                table_frame, text=title, font=ctk.CTkFont(weight="bold")
            ).grid(row=0, column=col, padx=4, pady=2, sticky="w")

        self.table_frame = ctk.CTkScrollableFrame(table_frame)
        self.table_frame.grid(row=1, column=0, columnspan=len(columns), sticky="nsew")
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Status bar
        self.status_var = ctk.StringVar(value="Ready")
        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 5))
        self.progress_bar.set(0)

        status_label = ctk.CTkLabel(self, textvariable=self.status_var, anchor="w")
        status_label.pack(fill="x", padx=10, pady=(0, 10))

    def _toggle_geo(self):
        if self.use_geo_var.get():
            self.location_entry.configure(state="disabled")
            self._auto_detect_location()
        else:
            self.location_entry.configure(state="normal")

    def _auto_detect_location(self):
        def _detect():
            loc = detect_location()
            if loc and loc["city"]:
                self.location_entry.configure(placeholder_text=loc["city"])
        threading.Thread(target=_detect, daemon=True).start()

    def _start_scrape(self):
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Input Required", "Please enter a keyword.")
            return

        location = ""
        if self.use_geo_var.get():
            loc = detect_location()
            if loc and loc["city"]:
                location = loc["city"]
            else:
                location = self.location_entry.get().strip() or self.location_entry._placeholder_text
        else:
            location = self.location_entry.get().strip()
            if not location:
                messagebox.showwarning("Input Required", "Please enter a location.")
                return

        max_results = int(self.max_results_var.get())

        # Clear previous results
        self.results.clear()
        for w in self.table_frame.winfo_children():
            w.destroy()

        self.scrape_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.export_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.status_var.set("Starting scrape...")

        self.scraper = ScraperEngine(headless=True)
        threading.Thread(
            target=self._run_scrape,
            args=(keyword, location, max_results),
            daemon=True,
        ).start()

    def _run_scrape(self, keyword: str, location: str, max_results: int):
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
        row = len(self.results)
        values = [
            str(row),
            result.name,
            result.phone,
            result.website,
            result.address,
            f"{result.rating} ({result.review_count})" if result.rating else "",
        ]
        for col, val in enumerate(values):
            lbl = ctk.CTkLabel(self.table_frame, text=val, anchor="w", wraplength=200)
            lbl.grid(row=row, column=col, padx=4, pady=1, sticky="w")
        self.status_var.set(f"Scraped {len(self.results)} results...")
        self.progress_bar.set(min(len(self.results) / int(self.max_results_var.get()), 1.0))

    def _on_scrape_done(self, results: list[BusinessResult]):
        self.scrape_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.export_btn.configure(state="normal" if results else "disabled")
        self.status_var.set(f"✅ Done — {len(results)} results found")
        self.progress_bar.set(1.0)

    def _on_scrape_error(self, error_msg: str):
        self.scrape_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.status_var.set(f"❌ Error: {error_msg}")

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
            self.status_var.set(f"✅ Exported to {os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
```

- [ ] **Step 3: Create main.py entry point**

```python
import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Create `tests/__init__.py`** (if not already created)

---

### Task 6: Install dependencies & verify run

- [ ] **Step 1: Install Python dependencies**

Run: `pip install -r requirements.txt`

- [ ] **Step 2: Install Playwright Chromium**

Run: `playwright install chromium`

- [ ] **Step 3: Run all tests**

Run: `pytest tests/ -v`
Expected: All tests pass (7 tests)

- [ ] **Step 4: Verify app launches**

Run: `python main.py`
Expected: GUI window appears
