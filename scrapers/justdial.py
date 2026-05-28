import asyncio
import random
from urllib.parse import parse_qs, urlparse

from playwright.async_api import Page
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from config.justdial import (
    MAX_PAGES,
    PAGE_SETTLE_MS,
    RATE_LIMIT,
    SEARCH_URL,
    SELECTORS,
    WA_POPUP_TIMEOUT,
)
from scrapers.base import BaseScraper
from utils.input_utils import focus_browser_window, human_click, human_scroll, random_mouse_drift
from utils.phone import normalize

_CONTENT_TIMEOUT = 20   # seconds to wait for body to have real text
_BLANK_RETRIES = 3       # retries before giving up on a blank page


class JustDialScraper(BaseScraper):
    async def scrape(self, location: str, category: str) -> list[dict]:  # type: ignore[override]
        loc_slug = location.strip().title().replace(" ", "-")
        cat_slug = category.strip().title().replace(" ", "-")
        base_url = SEARCH_URL.format(location=loc_slug, category=cat_slug)

        page = await self.launch()
        results: list[dict] = []

        try:
            print(f"  Navigating to {base_url}")
            await self._load_with_content_wait(page, base_url)

            canonical = page.url.rstrip("/")
            print(f"  Canonical URL: {canonical}")

            for page_num in range(1, MAX_PAGES + 1):
                if page_num > 1:
                    page_url = f"{canonical}/page-{page_num}"
                    print(f"  → Page {page_num}: {page_url}")
                    await self._load_with_content_wait(page, page_url)
                else:
                    print("  Scraping page 1…")

                await focus_browser_window(page)
                await human_scroll(page)
                await random_mouse_drift(page)

                cards = await page.query_selector_all(SELECTORS["listing_card"])
                print(f"  Found {len(cards)} cards")

                if not cards:
                    print("  No listing cards — stopping.")
                    break

                for card in cards:
                    record = await self._extract_card(page, card)
                    if record:
                        results.append(record)
                    await self._random_delay()

        finally:
            await self.close()

        return results

    async def _load_with_content_wait(self, page: Page, url: str) -> None:
        """Navigate and wait until the body has real content (not blank)."""
        for attempt in range(1, _BLANK_RETRIES + 1):
            await page.goto(url, wait_until="load", timeout=60_000)
            try:
                await page.wait_for_function(
                    "document.body && document.body.innerText.trim().length > 100",
                    timeout=_CONTENT_TIMEOUT * 1000,
                )
                await asyncio.sleep(PAGE_SETTLE_MS / 1000)
                return
            except PlaywrightTimeoutError:
                body_len = await page.evaluate("document.body.innerHTML.length")
                print(
                    f"  Page blank after {_CONTENT_TIMEOUT}s "
                    f"(body={body_len} chars), attempt {attempt}/{_BLANK_RETRIES}. "
                    "JustDial may be rate-limiting — waiting 30s…"
                )
                await asyncio.sleep(30)
        raise RuntimeError(
            f"JustDial returned a blank page for {url} after {_BLANK_RETRIES} retries. "
            "Wait a few minutes and try again."
        )

    async def _extract_card(self, page: Page, card) -> dict | None:  # type: ignore[no-untyped-def]
        try:
            name_el = await card.query_selector(SELECTORS["name"])
            name = (await name_el.inner_text()).strip() if name_el else ""

            addr_el = await card.query_selector(SELECTORS["address"])
            address = (await addr_el.inner_text()).strip() if addr_el else ""

            # Phone is already in the static HTML — no click needed
            phone_el = await card.query_selector(SELECTORS["phone"])
            raw_phone = (await phone_el.inner_text()).strip() if phone_el else ""
            call_number = normalize(raw_phone) if raw_phone else ""

            whatsapp_number = await self._extract_whatsapp(page, card)

            if not name and not call_number:
                return None

            return {
                "business_name": name,
                "address": address,
                "call_number": call_number,
                "whatsapp_number": whatsapp_number,
            }
        except Exception as exc:  # noqa: BLE001
            print(f"    Warning: failed to extract card — {exc}")
            return None

    async def _extract_whatsapp(self, page: Page, card) -> str:  # type: ignore[no-untyped-def]
        """Click the WhatsApp button (native on Windows) and intercept the popup URL."""
        try:
            btn = await card.query_selector(SELECTORS["whatsapp_btn"])
            if not btn:
                return ""
            async with page.expect_popup(timeout=WA_POPUP_TIMEOUT) as popup_info:
                await human_click(page, btn)
            popup = await popup_info.value
            wa_url = popup.url
            await popup.close()
            parsed = urlparse(wa_url)
            phone_param = parse_qs(parsed.query).get("phone", [])
            return normalize(phone_param[0]) if phone_param else ""
        except PlaywrightTimeoutError:
            return ""
        except Exception as exc:  # noqa: BLE001
            print(f"    Warning: WhatsApp extraction failed — {exc}")
            return ""

    async def _random_delay(self) -> None:
        delay = random.uniform(RATE_LIMIT["min_delay"], RATE_LIMIT["max_delay"])
        await asyncio.sleep(delay)

    async def run(self, location: str, category: str) -> list[dict]:
        return await self.scrape(location=location, category=category)
