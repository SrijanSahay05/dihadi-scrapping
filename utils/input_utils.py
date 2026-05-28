"""Platform-aware mouse / keyboard helpers.

On Windows: uses pyautogui to send real OS-level input events to the browser
window — completely undetectable by JS fingerprinting scripts.

On macOS / Linux: falls back to Playwright's built-in mouse API (still a
visible browser window, just without pyautogui).
"""

import asyncio
import platform
import random

_IS_WINDOWS = platform.system() == "Windows"

if _IS_WINDOWS:
    import pyautogui

    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.05  # small base pause between pyautogui calls


async def focus_browser_window(page) -> None:  # type: ignore[no-untyped-def]
    """Click the centre of the viewport so the OS gives keyboard focus to Chrome."""
    vp = page.viewport_size or {"width": 1366, "height": 768}
    cx, cy = vp["width"] // 2, vp["height"] // 2

    if _IS_WINDOWS:
        # Move mouse to centre of screen and click to ensure focus
        pyautogui.moveTo(cx, cy, duration=random.uniform(0.3, 0.6))
        pyautogui.click()
    else:
        await page.mouse.click(cx, cy)

    await asyncio.sleep(0.3)


async def human_scroll(page, total_pixels: int = 3200) -> None:  # type: ignore[no-untyped-def]
    """Scroll down the page in small natural increments."""
    step = random.randint(80, 160)
    steps = total_pixels // step

    if _IS_WINDOWS:
        vp = page.viewport_size or {"width": 1366, "height": 768}
        cx, cy = vp["width"] // 2, vp["height"] // 2
        pyautogui.moveTo(cx, cy, duration=0.2)

        for _ in range(steps):
            # pyautogui.scroll(-1) = one notch down; simulate multiple notches
            pyautogui.scroll(-random.randint(1, 3))
            await asyncio.sleep(random.uniform(0.08, 0.25))
    else:
        for _ in range(steps):
            await page.evaluate(f"window.scrollBy(0, {step})")
            await asyncio.sleep(random.uniform(0.08, 0.22))


async def human_click(page, element) -> None:  # type: ignore[no-untyped-def]
    """Click an element with a realistic mouse movement on Windows, direct on others."""
    if _IS_WINDOWS:
        box = await element.bounding_box()
        if box is None:
            await element.click()
            return
        # Aim for a random point inside the element (not always dead-centre)
        tx = box["x"] + random.uniform(box["width"] * 0.2, box["width"] * 0.8)
        ty = box["y"] + random.uniform(box["height"] * 0.2, box["height"] * 0.8)
        pyautogui.moveTo(tx, ty, duration=random.uniform(0.2, 0.5))
        await asyncio.sleep(random.uniform(0.05, 0.15))
        pyautogui.click()
        await asyncio.sleep(random.uniform(0.1, 0.3))
    else:
        await element.click()


async def random_mouse_drift(page) -> None:  # type: ignore[no-untyped-def]
    """Small random mouse movement — simulates idle human behaviour."""
    if not _IS_WINDOWS:
        return
    vp = page.viewport_size or {"width": 1366, "height": 768}
    x = random.randint(100, vp["width"] - 100)
    y = random.randint(100, vp["height"] - 100)
    pyautogui.moveTo(x, y, duration=random.uniform(0.3, 0.8))
    await asyncio.sleep(random.uniform(0.1, 0.4))
