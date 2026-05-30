import asyncio
import random
import re
from typing import Callable, List, Optional
from playwright.async_api import async_playwright, ElementHandle, Page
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
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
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
        self, page: Page, card_element: ElementHandle
    ) -> Optional[BusinessResult]:
        try:
            await card_element.click()
            await asyncio.sleep(random.uniform(1.0, 2.5))

            name_el = await page.query_selector("h1")
            name = await name_el.inner_text() if name_el else ""

            phone = ""
            phone_btn = await page.query_selector(
                'button[data-item-id*="phone"]'
            )
            if phone_btn:
                phone_data = await phone_btn.get_attribute("data-item-id")
                if phone_data:
                    phone = phone_data.replace("phone:tel:", "").strip()

            website = ""
            website_el = await page.query_selector(
                'a[data-item-id*="website"]'
            )
            if website_el:
                website = await website_el.get_attribute("href") or ""

            address = ""
            address_el = await page.query_selector(
                'button[data-item-id*="address"]'
            )
            if address_el:
                address_data = await address_el.get_attribute("data-item-id")
                if address_data:
                    address = address_data.replace("address:", "").strip()

            rating = None
            review_count = None
            rating_el = await page.query_selector(
                'div[role="feed"] ~ div span[aria-hidden="true"]'
            )
            if rating_el:
                rating_text = await rating_el.inner_text()
                match = re.search(r"([\d.]+)", rating_text)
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
