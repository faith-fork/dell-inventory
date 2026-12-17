from __future__ import annotations

import html
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from bs4 import BeautifulSoup

from .models import Component

FIELD_ALIASES = {
    "sku_number": ("SkuNumber", "skuNumber", "sku_number", "sku"),
    "sku_description": ("SkuDescription", "skuDescription", "sku_description"),
    "part_number": ("PartNumber", "partNumber", "part_number", "DellPartNumber"),
    "part_description": ("Description", "PartDescription", "partDescription", "part_description"),
    "quantity": ("Qty", "Quantity", "quantity", "qty"),
    "commodity_name": ("CommodityName", "commodityName", "commodity_name", "Commodity"),
}

def _first(mapping: Mapping[str, Any], aliases: tuple[str, ...]) -> Any:
    for key in aliases:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return ""

def classify_component(text: str) -> str:
    value = text.casefold()
    rules = (
        ("Processor", ("processor", "cpu", "xeon", "epyc")),
        ("Memory", ("memory", "dimm", "rdimm", "lrdimm", "ddr4", "ddr5")),
        ("Storage", ("hard drive", "hdd", "ssd", "nvme", "sas", "sata", "solid state", "drive")),
        ("Network", ("network", "ethernet", "nic", "converged network", "infiniband", "sfp", "rj45")),
        ("RAID / Storage Controller", ("perc", "raid controller", "hba", "host bus adapter")),
        ("GPU / Accelerator", ("gpu", "nvidia", "accelerator")),
        ("Power", ("power supply", "power supply unit", "psu")),
        ("Chassis / Cooling", ("fan", "heatsink", "chassis", "backplane", "riser", "bezel")),
    )
    for category, needles in rules:
        if any(needle in value for needle in needles):
            return category
    return "Other"

def _walk_records(value: Any):
    """Yield SKU-like mappings while avoiding duplicate nested piece-part records."""
    if isinstance(value, Mapping):
        has_parts = any(key in value for key in ("Parts", "parts", "Part", "part"))
        if any(k in value for k in ("SkuNumber", "SkuDescription", "PartNumber", "Description", "Parts")):
            yield value
        for key, child in value.items():
            if has_parts and key in ("Parts", "parts", "Part", "part"):
                continue
            yield from _walk_records(child)
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for child in value:
            yield from _walk_records(child)

def _extract_parts_container(record: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    for key in ("Parts", "parts", "Part", "part"):
        value = record.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, Mapping)]
        if isinstance(value, Mapping):
            return [value]
    return []

def components_from_payload(payload: Any) -> list[Component]:
    components: list[Component] = []
    seen: set[str] = set()
    for record in _walk_records(payload):
        parts = _extract_parts_container(record)
        for part in (parts or [record]):
            sku = str(_first(record, FIELD_ALIASES["sku_number"]) or _first(part, FIELD_ALIASES["sku_number"]) or "")
            sku_desc = str(_first(record, FIELD_ALIASES["sku_description"]) or _first(part, FIELD_ALIASES["sku_description"]) or "")
            part_no = str(_first(part, FIELD_ALIASES["part_number"]) or _first(record, FIELD_ALIASES["part_number"]) or "")
            description = str(_first(part, FIELD_ALIASES["part_description"]) or _first(record, FIELD_ALIASES["part_description"]) or "")
            qty = str(_first(part, FIELD_ALIASES["quantity"]) or _first(record, FIELD_ALIASES["quantity"]) or "")
            commodity = str(_first(part, FIELD_ALIASES["commodity_name"]) or _first(record, FIELD_ALIASES["commodity_name"]) or "")
            if not any((sku, sku_desc, part_no, description, qty, commodity)):
                continue
            identity = json.dumps([sku, sku_desc, part_no, description, qty, commodity], ensure_ascii=False)
            if identity in seen:
                continue
            seen.add(identity)
            components.append(Component(
                sku_number=sku, sku_description=sku_desc, part_number=part_no,
                part_description=description, quantity=qty, commodity_name=commodity,
                category=classify_component(" ".join((sku_desc, description, commodity))),
                raw=dict(part),
            ))
    return components

def _decode_json_candidate(candidate: str) -> Any | None:
    text = candidate.strip().rstrip(";")
    for _ in range(3):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            decoded = html.unescape(text)
            if decoded == text:
                break
            text = decoded
    return None

def extract_embedded_payload(page_html: str) -> Any:
    """Find Dell's embedded original-configuration parts JSON in returned HTML."""
    soup = BeautifulSoup(page_html, "html.parser")
    for node in soup.find_all(attrs={"id": re.compile(r"hdnParts", re.I)}):
        value = node.get("value") or node.get_text()
        payload = _decode_json_candidate(str(value))
        if payload is not None:
            return payload

    patterns = (
        re.compile(r"hdnParts\s*[:=]\s*['\"](.*?)['\"]\s*[,;]", re.I | re.S),
        re.compile(r"(?:var\s+)?(?:parts|originalConfiguration|originalConfig)\s*=\s*(['\"])(.*?)\1", re.I | re.S),
    )
    for index, pattern in enumerate(patterns):
        for match in pattern.finditer(page_html):
            candidate = match.group(1) if index == 0 else match.group(2)
            payload = _decode_json_candidate(candidate)
            if payload is not None:
                return payload

    for script in soup.find_all("script", type="application/json"):
        payload = _decode_json_candidate(script.string or script.get_text())
        if payload is not None and components_from_payload(payload):
            return payload
    raise ValueError(
        "Could not locate Dell's original-configuration payload in the returned page. "
        "Dell may have changed its page markup or data delivery mechanism."
    )
