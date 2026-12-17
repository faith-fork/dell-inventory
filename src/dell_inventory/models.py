"""Typed models for Dell original factory configuration data."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

@dataclass
class Component:
    description: str
    category: str = "Other"
    quantity: int | None = None
    part_number: str | None = None
    source_section: str | None = None
    raw_text: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class SystemConfiguration:
    service_tag: str
    manufacturer: str = "Dell Inc."
    model: str | None = None
    source_url: str | None = None
    retrieved_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    page_title: str | None = None
    components: list[Component] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "service_tag": self.service_tag,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "configuration_type": "original_factory_configuration",
            "source_url": self.source_url,
            "retrieved_at": self.retrieved_at,
            "page_title": self.page_title,
            "components": [c.to_dict() for c in self.components],
            "warnings": list(self.warnings),
        }
