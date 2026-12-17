from __future__ import annotations

import re
import time

import requests
from bs4 import BeautifulSoup

from .models import ServerConfiguration
from .parser import components_from_payload, extract_embedded_payload
from .providers import ConfigurationProvider


class DellSupportError(RuntimeError):
    """Dell Support lookup or extraction failed."""


class DellSupportClient(ConfigurationProvider):
    """Unofficial parser for Dell's public Support configuration page.

    This adapter is retained as a best-effort source. It is not a Dell-supported
    public API integration and must not be confused with the future TechDirect
    as-shipped configuration provider.
    """

    BASE_URL = "https://www.dell.com/support/home/en-in/product-support/servicetag/{tag}/configuration"

    def __init__(self, timeout: float = 30, delay_seconds: float = 1.5, session: requests.Session | None = None):
        self.timeout = timeout
        self.delay_seconds = delay_seconds
        self.session = session or requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; DellFactoryInventory/0.1)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-IN,en;q=0.9",
        })

    @staticmethod
    def validate_service_tag(tag: str) -> str:
        normalized = tag.strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{5,15}", normalized):
            raise ValueError(f"Invalid Service Tag format: {tag!r}")
        return normalized

    def lookup(self, service_tag: str) -> ServerConfiguration:
        tag = self.validate_service_tag(service_tag)
        url = self.BASE_URL.format(tag=tag)
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise DellSupportError(f"Dell Support request failed for {tag}: {exc}") from exc
        if self.delay_seconds:
            time.sleep(self.delay_seconds)
        try:
            payload = extract_embedded_payload(response.text)
        except ValueError as exc:
            soup = BeautifulSoup(response.text, "html.parser")
            title = soup.title.get_text(" ", strip=True) if soup.title else "unknown"
            raise DellSupportError(
                f"Dell returned a page but no recognized configuration payload for {tag}. "
                f"Page title: {title}. {exc}"
            ) from exc
        components = components_from_payload(payload)
        if not components:
            raise DellSupportError(f"Dell page contained no recognizable components for {tag}.")
        config = ServerConfiguration(
            service_tag=tag, source_url=response.url, components=components, raw_payload=payload
        )
        config.model = self._find_model(response.text)
        config.product_name = config.model
        return config

    @staticmethod
    def _find_model(page_html: str) -> str:
        soup = BeautifulSoup(page_html, "html.parser")
        for selector in ("h1", "[data-testid='product-name']", ".product-name"):
            node = soup.select_one(selector)
            if node:
                value = node.get_text(" ", strip=True)
                if value:
                    return value
        return ""
