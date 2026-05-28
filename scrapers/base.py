import platform
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from playwright.async_api import BrowserContext, Page, async_playwright

# Persistent profile dir — accumulates cookies / JD session across runs
PROFILE_DIR = str(Path.home() / ".justdial-chrome-profile")

_BROWSER_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-dev-shm-usage",
    "--disable-infobars",
]

_IS_WINDOWS = platform.system() == "Windows"


class BaseScraper(ABC):
    """Playwright Chrome with a persistent profile, always visible (non-headless).

    On Windows the browser window is controlled via OS-level pyautogui calls
    for scrolling / clicking, so JustDial's JS fingerprinting sees only real
    hardware input events.  DOM reading still goes through Playwright selectors.

    The persistent profile at ~/.justdial-chrome-profile accumulates cookies
    and JD session tokens across runs, making the browser look like a returning
    human user rather than a fresh automation session.
    """

    def __init__(self) -> None:
        self._playwright: Any = None
        self._context: BrowserContext | None = None

    async def launch(self) -> Page:
        self._playwright = await async_playwright().start()
        self._context = await self._playwright.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            channel="chrome",
            args=_BROWSER_ARGS,
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            locale="en-IN",
        )
        page = await self._context.new_page()
        return page

    async def close(self) -> None:
        if self._context:
            await self._context.close()
        if self._playwright:
            await self._playwright.stop()

    @abstractmethod
    async def scrape(self, **kwargs: Any) -> list[dict]: ...
