"""Playwright-based Dell Support lookup; does not bypass access controls."""
from __future__ import annotations
import re
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright
from .parser import parse_dell_product_specifications

SUPPORT_URL = "https://www.dell.com/support/contractservices/en-in"

class DellLookupError(RuntimeError):
    """Dell Support lookup or extraction failed."""

def validate_service_tag(value: str) -> str:
    tag = value.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{5,7}", tag):
        raise ValueError(f"Invalid Service Tag format: {value!r}")
    return tag

def lookup_factory_configuration(service_tag: str, headless: bool = True, timeout_ms: int = 30000):
    tag = validate_service_tag(service_tag)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        try:
            page.goto(SUPPORT_URL, wait_until="domcontentloaded", timeout=timeout_ms)
            selectors = ['input[placeholder*="Service Tag" i]', 'input[aria-label*="Service Tag" i]', 'input[name*="serviceTag" i]', 'input[id*="serviceTag" i]']
            field = None
            for selector in selectors:
                candidate = page.locator(selector).first
                try:
                    if candidate.count() and candidate.is_visible():
                        field = candidate
                        break
                except Exception:
                    continue
            if field is None:
                raise DellLookupError("Service Tag input was not found. Dell may have changed its page layout.")
            field.fill(tag)
            submit = page.get_by_role("button", name=re.compile("search|submit|lookup", re.I))
            if submit.count():
                submit.first.click()
            else:
                field.press("Enter")
            page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
            page.wait_for_timeout(1200)
            for label in ("Device Details", "Product Specifications", "Original Configuration"):
                link = page.get_by_text(label, exact=False).first
                try:
                    if link.count() and link.is_visible():
                        link.click(timeout=5000)
                        page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
                        page.wait_for_timeout(800)
                except PlaywrightTimeoutError:
                    continue
            result = parse_dell_product_specifications(page.content(), tag, page.url)
            if not result.components:
                excerpt = " ".join(page.locator("body").inner_text().split())[:400]
                raise DellLookupError(f"No component data parsed at {page.url}. Page excerpt: {excerpt}")
            return result
        finally:
            browser.close()
