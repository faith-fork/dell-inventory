from __future__ import annotations

from typing import Protocol

from .models import ServerConfiguration


class ConfigurationProvider(Protocol):
    """Contract for a source of original factory-shipped configurations.

    Implementations must return normalized records. Keep source-specific
    authentication and payload parsing inside the provider adapter.
    """

    def lookup(self, service_tag: str) -> ServerConfiguration:
        """Return the original configuration for one Dell Service Tag."""
        ...
