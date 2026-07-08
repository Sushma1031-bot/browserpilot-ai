"""
BrowserPilot AI - Browser Agent
A thin, reusable wrapper around Playwright. Every browser interaction the
rest of the system needs goes through here so retry/error-recovery logic
lives in exactly one place.
"""
import asyncio
import os
import time
from typing import Callable, Optional

from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    TimeoutError as PlaywrightTimeoutError,
    async_playwright,
)

from config import settings

LogFn = Callable[[str, str], None]  # (message, level) -> None


class BrowserAgent:
    """Owns a single browser + context + set of tabs for one task run."""

    def __init__(self, task_id: str, log_fn: Optional[LogFn] = None):
        self.task_id = task_id
        self._log = log_fn or (lambda msg, level="info": None)
        self._playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.pages: dict[str, Page] = {}
        self.active_tab: Optional[str] = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def launch(self) -> None:
        self._playwright = await async_playwright().start()
        self.browser = await self._playwright.chromium.launch(headless=settings.HEADLESS)
        self.context = await self.browser.new_context(
            viewport={"width": 1440, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ),
        )
        self.context.set_default_timeout(settings.BROWSER_TIMEOUT_MS)
        self._log("Browser launched", "info")

    async def close(self) -> None:
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self._playwright:
                await self._playwright.stop()
            self._log("Browser closed", "info")
        except Exception as exc:  # noqa: BLE001 - never crash on teardown
            self._log(f"Error while closing browser: {exc}", "warning")

    # ------------------------------------------------------------------
    # Tabs
    # ------------------------------------------------------------------

    async def open_tab(self, tab_name: str, url: Optional[str] = None) -> Page:
        page = await self.context.new_page()
        self.pages[tab_name] = page
        self.active_tab = tab_name
        if url:
            await self.open_url(url, tab_name=tab_name)
        return page

    def switch_tab(self, tab_name: str) -> Page:
        if tab_name not in self.pages:
            raise ValueError(f"Unknown tab '{tab_name}'")
        self.active_tab = tab_name
        self._log(f"Switched to tab '{tab_name}'", "info")
        return self.pages[tab_name]

    def _page(self, tab_name: Optional[str] = None) -> Page:
        name = tab_name or self.active_tab
        if name is None or name not in self.pages:
            raise RuntimeError("No active browser tab. Call open_tab() first.")
        return self.pages[name]

    # ------------------------------------------------------------------
    # Navigation with retry
    # ------------------------------------------------------------------

    async def open_url(self, url: str, tab_name: Optional[str] = None) -> None:
        page = self._page(tab_name)
        last_error = None
        for attempt in range(1, settings.NAV_RETRY_COUNT + 2):
            try:
                await page.goto(url, wait_until="domcontentloaded")
                self._log(f"Opened {url}", "info")
                return
            except PlaywrightTimeoutError as exc:
                last_error = exc
                self._log(f"Navigation to {url} timed out (attempt {attempt}), retrying...", "warning")
                await asyncio.sleep(1.5 * attempt)
        self._log(f"Failed to open {url} after retries: {last_error}", "error")
        raise last_error

    # ------------------------------------------------------------------
    # Interaction primitives, each with graceful retry/fallback
    # ------------------------------------------------------------------

    async def click(self, selector: str, tab_name: Optional[str] = None, timeout: int = 8000) -> bool:
        page = self._page(tab_name)
        try:
            await page.click(selector, timeout=timeout)
            self._log(f"Clicked '{selector}'", "info")
            return True
        except PlaywrightTimeoutError:
            self._log(f"Click failed for selector '{selector}', will attempt recovery", "warning")
            return False

    async def type_text(self, selector: str, text: str, tab_name: Optional[str] = None, submit: bool = False) -> bool:
        page = self._page(tab_name)
        try:
            await page.fill(selector, text, timeout=8000)
            self._log(f"Typed '{text}' into '{selector}'", "info")
            if submit:
                await page.press(selector, "Enter")
            return True
        except PlaywrightTimeoutError:
            self._log(f"Could not type into '{selector}'", "warning")
            return False

    async def select_dropdown(self, selector: str, value: str, tab_name: Optional[str] = None) -> bool:
        page = self._page(tab_name)
        try:
            await page.select_option(selector, label=value)
            self._log(f"Selected '{value}' in dropdown '{selector}'", "info")
            return True
        except Exception as exc:  # noqa: BLE001
            self._log(f"Dropdown selection failed for '{selector}': {exc}", "warning")
            return False

    async def set_checkbox(self, selector: str, checked: bool = True, tab_name: Optional[str] = None) -> bool:
        page = self._page(tab_name)
        try:
            if checked:
                await page.check(selector)
            else:
                await page.uncheck(selector)
            self._log(f"Set checkbox '{selector}' to {checked}", "info")
            return True
        except Exception as exc:  # noqa: BLE001
            self._log(f"Checkbox toggle failed for '{selector}': {exc}", "warning")
            return False

    async def upload_file(self, selector: str, file_path: str, tab_name: Optional[str] = None) -> bool:
        page = self._page(tab_name)
        try:
            await page.set_input_files(selector, file_path)
            self._log(f"Uploaded file '{file_path}' to '{selector}'", "info")
            return True
        except Exception as exc:  # noqa: BLE001
            self._log(f"File upload failed for '{selector}': {exc}", "warning")
            return False

    async def scroll_to_bottom(self, tab_name: Optional[str] = None, steps: int = 6, pause_ms: int = 300) -> None:
        page = self._page(tab_name)
        for _ in range(steps):
            await page.evaluate("window.scrollBy(0, window.innerHeight)")
            await page.wait_for_timeout(pause_ms)
        self._log("Scrolled through page", "info")

    async def wait_for_selector(self, selector: str, tab_name: Optional[str] = None, timeout: int = 10000) -> bool:
        page = self._page(tab_name)
        try:
            await page.wait_for_selector(selector, timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # ------------------------------------------------------------------
    # Extraction
    # ------------------------------------------------------------------

    async def extract_text(self, selector: str, tab_name: Optional[str] = None) -> list[str]:
        page = self._page(tab_name)
        elements = await page.query_selector_all(selector)
        texts = []
        for el in elements:
            content = await el.inner_text()
            if content and content.strip():
                texts.append(content.strip())
        self._log(f"Extracted {len(texts)} text nodes for '{selector}'", "info")
        return texts

    async def extract_table(self, table_selector: str, tab_name: Optional[str] = None) -> list[dict]:
        page = self._page(tab_name)
        rows = await page.query_selector_all(f"{table_selector} tr")
        data = []
        headers: list[str] = []
        for i, row in enumerate(rows):
            cells = await row.query_selector_all("th, td")
            values = [(await c.inner_text()).strip() for c in cells]
            if i == 0 and any(await c.evaluate("el => el.tagName") == "TH" for c in cells):
                headers = values
                continue
            if headers:
                data.append(dict(zip(headers, values)))
            else:
                data.append({"col_%d" % j: v for j, v in enumerate(values)})
        self._log(f"Extracted table with {len(data)} rows", "info")
        return data

    async def extract_prices(self, selector: str, tab_name: Optional[str] = None) -> list[float]:
        texts = await self.extract_text(selector, tab_name)
        prices = []
        for t in texts:
            cleaned = "".join(ch for ch in t if ch.isdigit() or ch == ".")
            if cleaned:
                try:
                    prices.append(float(cleaned))
                except ValueError:
                    continue
        return prices

    # ------------------------------------------------------------------
    # Screenshots
    # ------------------------------------------------------------------

    async def screenshot(self, name: str, tab_name: Optional[str] = None) -> str:
        page = self._page(tab_name)
        filename = f"{self.task_id}_{name}_{int(time.time() * 1000)}.png"
        path = os.path.join(settings.SCREENSHOTS_DIR, filename)
        await page.screenshot(path=path, full_page=False)
        self._log(f"Saved screenshot '{filename}'", "info")
        return path

    async def page_html(self, tab_name: Optional[str] = None) -> str:
        return await self._page(tab_name).content()

    async def current_url(self, tab_name: Optional[str] = None) -> str:
        return self._page(tab_name).url
