from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

@dataclass
class Component:
    sku_number: str = ""
    sku_description: str = ""
    part_number: str = ""
    part_description: str = ""
    quantity: str = ""
    commodity_name: str = ""
    category: str = "Other"
    raw: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class ServerConfiguration:
    service_tag: str
    source_url: str
    retrieved_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    manufacturer: str = "Dell Inc."
    model: str = ""
    product_name: str = ""
    configuration_type: str = "Original Configuration"
    components: list[Component] = field(default_factory=list)
    raw_payload: Any = None
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "service_tag": self.service_tag, "manufacturer": self.manufacturer,
            "model": self.model, "product_name": self.product_name,
            "configuration_type": self.configuration_type, "source_url": self.source_url,
            "retrieved_at": self.retrieved_at,
            "components": [component.to_dict() for component in self.components],
            "warnings": self.warnings, "raw_payload": self.raw_payload,
        }
