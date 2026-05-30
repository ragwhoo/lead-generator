# Google Maps Business Scraper — Design Spec

## Overview
A desktop GUI tool that scrapes Google Maps for local business listings based on a keyword and the user's geographic location. Extracts business name, phone number, website, address, rating, and review count.

## Architecture
Three layers: **GUI** → **Scraper Engine** → **Data Storage**

```
┌─────────────────────────────┐
│   CustomTkinter GUI         │  ← User input, results table, export
├─────────────────────────────┤
│   Scraper Engine            │  ← Playwright + Google Maps scraping
├─────────────────────────────┤
│   Data / Storage            │  ← JSON file, in-memory results, CSV export
└─────────────────────────────┘
```

## Data Model

```python
@dataclass
class BusinessResult:
    name: str
    phone: str
    website: str
    address: str
    rating: float | None
    review_count: int | None
```

## Scraper Engine

### API
- `search(keyword: str, location: str, max_results: int) -> List[BusinessResult]`

### Flow
1. Launch Playwright Chromium in headless mode (with anti-detection: user-agent rotation, viewport randomization)
2. Navigate to `https://www.google.com/maps/search/{keyword}+near+{location}`
3. Wait for the left-side listings panel to render
4. Scroll the listings panel repeatedly to trigger lazy loading (up to `max_results`)
5. For each listing card, click to open the detail panel on the right
6. Extract:
   - **Phone**: `button[data-item-id*="phone"]` → aria-label or text content
   - **Website**: `a[data-item-id*="website"]` → href
   - **Address**: address element in detail panel
   - **Rating / review count**: stars + review count text
7. Append to results, stream back via callback to GUI

### Error Handling
- Timeout per listing (5s) — skip if phone/website not found
- Retry on navigation failure (up to 2 retries)
- Rate limiting: 1–3s random delay between actions

## GUI Design

### Window Layout
- Title: "Google Maps Business Scraper"
- Single window, resizable (1024x768 default)

### Widgets (top to bottom)
| Widget | Type | Details |
|--------|------|---------|
| Keyword | CTkEntry | Placeholder: "e.g., plumbers, dentists" |
| Location | CTkEntry | Auto-filled from geo detection |
| Use My Location | CTkCheckbox | If checked, override location entry with IP geo |
| Max Results | CTkOptionMenu | Options: 10, 20, 50, 100 |
| Start Scraping | CTkButton | Triggers scrape in background thread |
| Export CSV | CTkButton | Saves table contents to CSV file dialog |
| Results Table | CTkScrollableFrame | Headers: #, Name, Phone, Website, Address, Rating |
| Status Bar | CTkLabel | Shows progress: "Scraping 5/20...", "✅ Done" |
| Progress Bar | CTkProgressBar | Indeterminate during scrape |

### Threading
- Scraper runs in `threading.Thread` to keep UI responsive
- Results callback updates the table row-by-row via `after()` to stay thread-safe
- Cancel button to stop mid-scrape (sets a threading.Event flag)

## Storage & Export
- **Default save**: `results/` directory as JSON with timestamp
- **Export**: CSV via `csv.writer` with a save-file dialog (`filedialog.asksaveasfilename`)

## Dependencies

### Python packages
- `playwright` — browser automation
- `customtkinter` — modern GUI
- `geocoder` — IP-based location detection
- `requests` — fallback geo API calls

### External
- Chromium browser (auto-installed via `playwright install chromium`)

## Non-Goals
- No authentication/login support
- No scheduling or recurring scrape
- No database — flat file storage only
