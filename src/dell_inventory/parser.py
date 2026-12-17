"""Best-effort parser for Dell Product Specifications HTML."""
from __future__ import annotations
import re
from bs4 import BeautifulSoup, Tag
from .models import Component, SystemConfiguration

CATEGORY_RULES = (
    ("CPU", ("processor", "xeon", "intel core", "epyc", "cpu")),
    ("Memory", ("memory", "dimm", "rdimm", "lrdimm", "ddr4", "ddr5")),
    ("Storage", ("hard drive", "hdd", "ssd", "solid state", "nvme", "sas", "sata", "drive")),
    ("Network", ("network", "nic", "ethernet", "broadcom", "mellanox", "qlogic")),
    ("RAID", ("raid", "perc", "sas controller", "storage controller")),
    ("GPU", ("gpu", "graphics", "nvidia", "amd instinct")),
    ("Power", ("power supply", "psu", "watt power")),
    ("PCIe / Expansion", ("pcie", "pci-e", "riser", "host bus adapter", "hba", "fibre channel")),
)

def classify_description(description: str) -> str:
    lowered = description.casefold()
    for category, keywords in CATEGORY_RULES:
        if any(word in lowered for word in keywords):
            return category
    return "Other"

def _clean(value: str) -> str:
    return re.sub(r"\\s+", " ", value).strip()

def _quantity(text: str) -> int | None:
    match = re.search(r"\\b(?:qty|quantity)\\s*[:x]?\\s*(\\d+)\\b", text, re.I)
    if match:
        return int(match.group(1))
    match = re.match(r"\\s*(\\d+)\\s*[x×]\\s+", text)
    return int(match.group(1)) if match else None

def _part_number(text: str) -> str | None:
    for pattern in (r"\\b(?:part\\s*(?:number|#|no\\.?))\\s*[:#]?\\s*([A-Z0-9][A-Z0-9-]{3,})", r"\\bDP/N\\s*[:#]?\\s*([A-Z0-9-]{4,})"):
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1)
    return None

def parse_dell_product_specifications(html: str, service_tag: str, source_url: str | None = None) -> SystemConfiguration:
    """Extract component rows and retain each complete source row as raw text."""
    soup = BeautifulSoup(html, "html.parser")
    config = SystemConfiguration(
        service_tag=service_tag.strip().upper(), source_url=source_url,
        page_title=soup.title.get_text(" ", strip=True) if soup.title else None,
    )
    page_text = _clean(soup.get_text(" ", strip=True))
    model = re.search(r"PowerEdge\\s+[A-Z0-9-]+", page_text, re.I)
    if model:
        config.model = model.group(0)

    seen: set[tuple[str, str | None]] = set()
    def add(raw: str, section: str | None) -> None:
        raw = _clean(raw)
        if len(raw) < 5 or raw.casefold() in {"description", "product specifications", "original configuration"}:
            return
        key = (raw, section)
        if key in seen:
            return
        seen.add(key)
        config.components.append(Component(
            description=raw, category=classify_description(raw), quantity=_quantity(raw),
            part_number=_part_number(raw), source_section=section, raw_text=raw,
        ))

    for table in soup.find_all("table"):
        heading = table.find_previous(["h1", "h2", "h3", "h4", "caption"])
        section = _clean(heading.get_text(" ", strip=True)) if heading else None
        for tr in table.find_all("tr"):
            cells = [_clean(cell.get_text(" ", strip=True)) for cell in tr.find_all(["th", "td"])]
            if cells:
                add(" | ".join(cell for cell in cells if cell), section)

    if not config.components:
        for heading in soup.find_all(["h2", "h3", "h4"]):
            section = _clean(heading.get_text(" ", strip=True))
            container = heading.find_parent(["section", "div"]) or heading.parent
            if isinstance(container, Tag):
                for node in container.find_all(["li", "tr"]):
                    add(node.get_text(" ", strip=True), section)

    if not config.components:
        config.warnings.append("No component rows found; Dell page layout may have changed or the page may not contain Original Configuration.")
    return config
