from __future__ import annotations

from typing import Any, Protocol


class IntentCatalog(Protocol):
    def load(self) -> list[dict[str, Any]]:
        """Return the currently available intent definitions."""
